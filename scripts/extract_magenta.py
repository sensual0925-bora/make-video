#!/usr/bin/env python3
"""브라우저 캡처(자홍 테두리)에서 안쪽만 잘라 1000x1000 저장. 사용: python3 extract_magenta.py shot.png out.jpg"""
import sys, numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(int)
mask = (a[:,:,0]>180)&(a[:,:,1]<90)&(a[:,:,2]>180)
ys, xs = np.where(mask)
x0,x1,y0,y1 = xs.min(),xs.max(),ys.min(),ys.max(); pad=4
crop = im.crop((x0+pad, y0+pad, x1-pad, y1-pad))
crop.resize((1000,1000), Image.LANCZOS).filter(ImageFilter.UnsharpMask(0.8,40,2)).save(out, quality=92)
