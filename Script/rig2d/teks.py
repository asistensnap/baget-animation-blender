"""Tempel teks dialog ke film.  python teks.py <waktu.json> <film.mp4> <keluar.mp4> [suara.wav]"""
import sys, json, os, subprocess, tempfile
from naskah import NASKAH
WK = json.load(open(sys.argv[1], encoding='utf-8')); D = tempfile.mkdtemp(); B = []
NK = {i: s for i, _, s, _ in NASKAH}; gab = lambda g: ' '.join(x[0] for x in g)
for b in WK['baris']:
    k = iter(b['kata']); U = []
    for w in NK[b['id']].split(): q = [next(k) for _ in w.split('-')]; U.append((w, q[0][1], q[-1][2]))      # "senyum-senyum" tetap satu
    F = [[]]
    for u in U:
        F[-1].append(u)
        if u[0][-1] in '.,!?': F.append([])
    F = [f for f in F if f]; G = []
    for f in F:                                            # gabung potongan pendek, belah yang panjang di tengah
        if G and len(gab(G[-1] + f)) <= 23 and (len(gab(f)) < 10) and (G[-1][-1][0][-1] == ',' or G[-1][-1][0].endswith('...')): G[-1] += f; continue
        if len(gab(f)) > 24: m = min(range(1, len(f)), key=lambda i: abs(len(gab(f[:i])) - len(gab(f[i:])) + .5)); G += [f[:m], f[m:]]
        else: G.append(f)
    B += [(b, g) for g in G]
C = [dict(t=' '.join(x[0] for x in g), a=g[0][1] - .06, z=g[-1][2] + .22, w='Y' if b['siapa'] == 'Y' else 'A') for b, g in B]
for c, d in zip(C, C[1:]): c['z'] = min(c['z'], d['a'])
json.dump([dict(t=c['t'], w=c['w']) for c in C], open(D + '/t.json', 'w', encoding='utf-8'), ensure_ascii=False)
open(D + '/g.ps1', 'w', encoding='utf-8-sig').write(r'''param($d)
Add-Type -AssemblyName System.Drawing
$i=0; foreach($c in (Get-Content "$d\t.json" -Raw -Encoding UTF8 | ConvertFrom-Json)){
$b=New-Object System.Drawing.Bitmap 1080,200; $g=[System.Drawing.Graphics]::FromImage($b); $g.SmoothingMode='AntiAlias'
$p=New-Object System.Drawing.Drawing2D.GraphicsPath; $f=New-Object System.Drawing.StringFormat; $f.Alignment='Center'; $f.LineAlignment='Center'; $f.FormatFlags='NoWrap'
$p.AddString($c.t,(New-Object System.Drawing.FontFamily 'Arial Black'),0,60,(New-Object System.Drawing.RectangleF 0,0,1080,200),$f)
$o=New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(235,20,14,10)),15; $o.LineJoin='Round'; $g.DrawPath($o,$p)
$k=if($c.w -eq 'Y'){[System.Drawing.Color]::FromArgb(255,214,92)}else{[System.Drawing.Color]::White}
$g.FillPath((New-Object System.Drawing.SolidBrush $k),$p); $b.Save(("$d\{0:d3}.png" -f $i),[System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $b.Dispose(); $i++ }''')
subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', D + '/g.ps1', D.replace('/', '\\')], check=True)
# satu jalur teks (concat gambar) supaya cukup satu overlay
kos = D + '/kosong.png'; subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=black@0:s=1080x200,format=rgba','-frames:v','1',kos], check=True); L = []; t = 0
for i, c in enumerate(C):
    if c['a'] > t + .001: L.append((kos, c['a'] - t))
    L.append((f'{D}/{i:03d}.png', c['z'] - max(c['a'], t))); t = c['z']
L.append((kos, WK['total'] + 1 - t)); open(D + '/l.txt', 'w', encoding='utf-8').write('ffconcat version 1.0\n' + ''.join(f"file '{f}'\nduration {d:.4f}\n" for f, d in L) + f"file '{kos}'\n")
s = ['-i', sys.argv[4]] if len(sys.argv) > 4 else []
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[2],'-f','concat','-safe','0','-i',D + '/l.txt',*s,'-filter_complex','[1:v]fps=60,format=rgba[t];[0:v][t]overlay=0:1390:eof_action=pass:format=auto,format=yuv420p[v]','-map','[v]','-map','2:a' if s else '0:a','-c:v','libx264','-crf','17','-preset','faster','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[3]], check=True); print(len(C), 'teks:', ' | '.join(c['t'] for c in C))
