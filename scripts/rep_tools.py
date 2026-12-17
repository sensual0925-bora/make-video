#!/usr/bin/env python3
"""대표이미지(1000x1000) 작업 도구.

사용법
  # 1) 긴 상세페이지를 세로 조각으로 나눠 한눈에 보기 (좌표 찾기용)
  python3 rep_tools.py overview detail.jpg overview.jpg [조각수]

  # 2) 특정 구간에 100px 격자 + 좌표 표시 (절반 크기로 저장)
  python3 rep_tools.py grid detail.jpg y0 y1 grid.jpg

  # 3) 정사각 크롭 -> 1000x1000 JPEG
  python3 rep_tools.py crop detail.jpg out.jpg x0 y0 x1 y1

  # 4) 직사각 크롭 후 배경을 이어 붙여 정사각으로 (mean | reflect)
  python3 rep_tools.py pad detail.jpg out.jpg x0 y0 x1 y1 [mean|reflect]

  # 5) 대조 시트 (1x4)
  python3 rep_tools.py sheet out_sheet.jpg a.jpg b.jpg c.jpg d.jpg
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

Image.MAX_IMAGE_PIXELS = None
SIZE = 1000


def finish(im, out):
    im = im.convert('RGB').resize((SIZE, SIZE), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    im.save(out, quality=93)
    print('saved', out)


def overview(src, out, n=None):
    im = Image.open(src).convert('RGB')
    W, H = im.size
    n = int(n) if n else max(1, min(8, H // 1500 + 1))
    seg = H // n
    cols = [im.crop((0, i * seg, W, (i + 1) * seg)).resize((180, seg * 180 // W)) for i in range(n)]
    sh = Image.new('RGB', (186 * n, cols[0].size[1]), 'white')
    for i, c in enumerate(cols):
        sh.paste(c, (i * 186, 0))
    sh.save(out, quality=85)
    print(f'size={W}x{H} cols={n} seg={seg} scale={W/180:.2f}  (orig_y = col*seg + y*scale)')


def grid(src, y0, y1, out):
    y0, y1 = int(y0), int(y1)
    im = Image.open(src).convert('RGB')
    W = im.size[0]
    c = im.crop((0, y0, W, y1))
    d = ImageDraw.Draw(c)
    for y in range(0, y1 - y0, 100):
        d.line((0, y, W, y), fill=(255, 0, 0))
        d.text((2, y + 2), str(y0 + y), fill=(255, 0, 0))
    for x in range(0, W, 100):
        d.line((x, 0, x, y1 - y0), fill=(0, 140, 255))
        d.text((x + 2, 4), str(x), fill=(0, 140, 255))
    c.resize((W // 2, (y1 - y0) // 2)).save(out, quality=85)


def crop(src, out, x0, y0, x1, y1):
    im = Image.open(src).convert('RGB')
    finish(im.crop(tuple(map(int, (x0, y0, x1, y1)))), out)


def pad(src, out, x0, y0, x1, y1, mode='mean'):
    im = Image.open(src).convert('RGB')
    a = np.asarray(im.crop(tuple(map(int, (x0, y0, x1, y1))))).astype(float)
    h, w, _ = a.shape
    s = max(h, w)
    vertical = h < w
    if vertical:
        t = (s - h) // 2; b = s - h - t
        if mode == 'reflect':
            p1, p2 = a[2:t + 2][::-1], a[-b - 2:-2][::-1]
        else:
            p1 = np.repeat(a[2:14].mean(0, keepdims=True), t, 0)
            p2 = np.repeat(a[-14:-2].mean(0, keepdims=True), b, 0)
        full = np.vstack([p1, a, p2])
        m = np.zeros((s, s), np.uint8); m[:t + 4] = 255; m[t + h - 4:] = 255
    else:
        l = (s - w) // 2; r = s - w - l
        if mode == 'reflect':
            p1, p2 = a[:, 2:l + 2][:, ::-1], a[:, -r - 2:-2][:, ::-1]
        else:
            p1 = np.repeat(a[:, 2:14].mean(1, keepdims=True), l, 1)
            p2 = np.repeat(a[:, -14:-2].mean(1, keepdims=True), r, 1)
        full = np.hstack([p1, a, p2])
        m = np.zeros((s, s), np.uint8); m[:, :l + 4] = 255; m[:, s - r - 4:] = 255
    f = Image.fromarray(full.clip(0, 255).astype(np.uint8))
    bl = f.filter(ImageFilter.GaussianBlur(2 if mode == 'reflect' else 8))
    f = Image.composite(bl, f, Image.fromarray(m).filter(ImageFilter.GaussianBlur(4)))
    finish(f, out)


def sheet(out, *files):
    ths = [Image.open(f).convert('RGB').resize((400, 400)) for f in files]
    sh = Image.new('RGB', (410 * len(ths) + 5, 410), 'white')
    for i, t in enumerate(ths):
        sh.paste(t, (5 + i * 410, 5))
    sh.save(out, quality=88)


if __name__ == '__main__':
    cmd, *args = sys.argv[1:]
    {'overview': overview, 'grid': grid, 'crop': crop, 'pad': pad, 'sheet': sheet}[cmd](*args)
