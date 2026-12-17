#!/usr/bin/env python3
"""이미지 호스팅 없이 상세설명에 붙여넣는 QR 코드(HTML 표) 생성.
ESM 편집기는 iframe을 지우는 것으로 보여 유튜브 영상 대신 QR을 넣을 때 사용.
사용: python3 qr_html_snippet.py "https://youtu.be/영상ID" out.txt ["사용 영상 보기"]
필요: pip install qrcode
"""
import sys, qrcode
url, out = sys.argv[1], sys.argv[2]
title = sys.argv[3] if len(sys.argv) > 3 else '사용 영상 보기'
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4, box_size=1)
q.add_data(url); q.make(fit=True)
M = q.get_matrix(); n = len(M); px = 6
rows = []
for r in M:
    cells, i = [], 0
    while i < n:
        j = i
        while j < n and r[j] == r[i]: j += 1
        s = j - i; c = '#000000' if r[i] else '#ffffff'
        cs = f' colspan="{s}"' if s > 1 else ''
        cells.append(f'<td{cs} width="{s*px}" height="{px}" bgcolor="{c}" style="background:{c};padding:0;"></td>')
        i = j
    rows.append('<tr>' + ''.join(cells) + '</tr>')
table = (f'<table width="{n*px}" cellpadding="0" cellspacing="0" border="0" align="center" '
         f'style="width:{n*px}px;border-collapse:collapse;table-layout:fixed;font-size:0;line-height:0;margin:0 auto;">'
         + '<tr>' + ''.join(f'<td width="{px}" height="0" style="padding:0;height:0;"></td>' for _ in range(n)) + '</tr>'
         + ''.join(rows) + '</table>')
html = f'''<div style="max-width:860px;margin:0 auto;padding:40px 20px;text-align:center;background:#f4fbfa;font-family:'Malgun Gothic','Apple SD Gothic Neo',sans-serif;">
<p style="margin:0 0 20px;font-size:26px;font-weight:bold;color:#222222;">{title}</p>
<div style="display:inline-block;padding:10px;background:#ffffff;">{table}</div>
<p style="margin:18px 0 0;font-size:16px;color:#444444;line-height:1.6;">휴대폰 카메라로 QR 코드를 비추면<br>사용 영상으로 연결됩니다.</p>
</div>'''
open(out, 'w', encoding='utf-8').write(html)
print('saved', out, len(html), 'chars')
