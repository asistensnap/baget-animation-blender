"""Potong Bu Yati (kebaya, tampak samping, menghadap kanan) jadi bagian rig: badan, tangan, kaki.
   python potong_kebaya.py <gambar-periksa.png>"""
import sys, numpy as np; from dasar2d import *
SUMBER = __import__('os').path.expanduser('~/Pictures/Baget Animation Images/Character 3D CGI/Bu Yati.png'); KE = 'D:/Baget Animation Blender/01-Karakter/Bu-Yati/3-rig/2d/'
B = baca(SUMBER)[..., :3].astype(np.float32); I = B[195:845, 263:469][:, ::-1].copy(); h, w = I.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
KAKI = [(61,570),(61,598),(58.5,600),(55,607),(53,616),(52.7,626),(53,636),(60,638),(81,639),(95,641),(115,642.5),(135,642.5),(150,641),(160,638.5),(167,634),(167.5,627),(165.5,621),(160,619.5),(150,617.5),(140,613.5),(131,609),(120,602),(111,596),(108,590),(108,570)]
LENGAN = [(56,158),(48,172),(42,188),(40.5,200),(42.5,222),(46,245),(49,262),(52,278),(58,287),(61.5,297),(61.5,303),(65,306.5),(69,304),(71,301),(75,310),(83,321),(92,333),(97.5,342),(97.5,350),(97,358),(99,368),(101,378),(98.8,386),(100,390.5),(103,392.5),(105.5,398),(109,400),(113,399),(116,402.3),(120,401),(125,398),(129,399.5),(133,394),(136,385),(136.7,375),(135,364),(131,352),(126,341),(123,325),(118,310),(113,293),(111.5,287),(114.5,286),(114.5,282),(112,274),(108,266),(106,256),(107.5,240),(110,222),(112,200),(114,186),(110,170),(100,156),(78,150)]
# --- latar abu-abu dimodelkan lalu dilepas ---
kira = lebar(poligon([(15,40),(60,2),(85,5),(165,45),(170,130),(150,160),(205,260),(205,390),(190,590),(180,645),(45,645),(20,590),(0,380),(15,230),(20,160),(45,130)], h, w) > 0, 5); m = ~kira & (yy < 560)
f = lambda y, x: np.stack([np.ones_like(x), x/w, y/h, (x/w)**2, (y/h)**2, x*y/w/h, (y/h)**3], -1); lat = np.stack([f(yy, xx) @ np.linalg.lstsq(f(yy[m], xx[m]), I[m][:, c], rcond=None)[0] for c in range(3)], -1); print('sisa latar', np.abs(I - lat)[m].mean().round(2))
D = I - lat; d = np.abs(D).max(2) + 1.2 * np.abs((I[..., 0] - I[..., 2]) - (lat[..., 0] - lat[..., 2])); d = kabur(d, .6); luar = banjir((d < 17) | (yy > 592)); a = np.where(lebar(luar, 2), np.clip((d - 9) / 26, 0, 1), 1); a[luar & ~lebar(~luar, 1)] = 0; a *= np.clip(np.interp(xx[0], [0,25,40,60,90,125,150,166,167.5,176,183.5,206], [579,579.5,583.5,586.5,588.5,588,585,581.5,589,586,581,580])[None] - yy + .5, 0, 1)
F = np.clip(np.where(a[..., None] > .05, (I - (1 - a[..., None]) * lat) / np.maximum(a[..., None], .05), I), 0, 255)
# warna tepi ikut warna dalam supaya tidak ada garis abu-abu
inti = (a > .97) & ~lebar(luar, 2); t = kabur(F * inti[..., None], 1.6) / np.maximum(kabur(inti.astype(np.float32), 1.6), 1e-3)[..., None]; q = lebar(luar, 3) & (kabur(inti.astype(np.float32), 1.6) > .02); F[q] = .35 * F[q] + .65 * t[q]
lengan, kaki = poligon(LENGAN, h, w), poligon(KAKI, h, w)
# --- badan tanpa tangan: kain diambil dari tampak belakang (pola & ukurannya sama), terangnya diisi mulus dari sekitar ---
lub = lebar(lengan > .01, 4) | ((lebar(lengan > .01, 9)) & (xx > 95) & (yy > 175)) ; lub &= yy > 168; isi = F.copy()
kain = B[345:345 + 205, 752:752 + 100]; dt = kain - kabur(kain, 9); isi_d = np.zeros_like(F); isi_d[165:370, 34:134] = dt
hem = lub & (yy >= 352) & (yy < 384); geser = np.clip(yy + 5, 0, h - 1).astype(int), np.clip(xx + 49, 0, 196).astype(int); bawah = np.interp(xx[0], [88, 100, 120, 142], [374, 376.5, 378.5, 380.5])[None]
def membran(A, L, n=900):
    A = A.copy(); g = lebar(L, 1); A[L] = A[lebar(L, 3) & ~L].mean(0); y0, y1, x0, x1 = np.nonzero(g)[0].min() - 1, np.nonzero(g)[0].max() + 2, np.nonzero(g)[1].min() - 1, np.nonzero(g)[1].max() + 2; P, Q = A[y0:y1, x0:x1], L[y0:y1, x0:x1]
    for _ in range(n): r = (np.roll(P, 1, 0) + np.roll(P, -1, 0) + np.roll(P, 1, 1) + np.roll(P, -1, 1)) / 4; P[Q] = P[Q] + 1.0 * (r - P)[Q]
    return A
atas = lub & (yy < bawah); rok = lub & (yy >= bawah); hal = kabur(F, 5)
HB = np.where((yy < bawah)[..., None], hal, kabur(F, 5)); kebaya = (yy < bawah - 3); sah = lambda s: (kabur(F * s[..., None], 6) / np.maximum(kabur(s.astype(np.float32), 6), 1e-3)[..., None])
s1 = (a > .9) & ~lub & kebaya; L1 = membran(sah(s1), lub | ~s1 & lebar(lub, 2)); isi[atas] = (L1 + isi_d * 1.05)[atas]
G = F[geser[0], geser[1]]; hh = ss((yy - (bawah - 22)) / 8) * atas; isi = isi * (1 - hh[..., None]) + G * hh[..., None]
R = F[np.clip(yy + 34, 0, h - 1).astype(int), xx.astype(int)]; gelap = .55 + .45 * ss((yy - bawah) / 16); isi[rok] = (R * gelap[..., None])[rok]
hl = kabur(lub.astype(np.float32), 1.2)[..., None] * lebar(lub, 2)[..., None]; isi = F * (1 - hl) + isi * hl
# belahan samping kebaya disambung
badan = np.dstack([isi, a * 255])
# --- tangan ---
T = F.copy(); tb = lebar(lengan < .6, 2); td = kabur(F * (~tb)[..., None], 1.5) / np.maximum(kabur((~tb).astype(np.float32), 1.5), 1e-3)[..., None]; g = tb & (kabur((~tb).astype(np.float32), 1.5) > .02) & (yy > 306); T[g] = .5 * T[g] + .5 * td[g]
tangan = np.dstack([T, lengan * ss((yy - 150) / 14) * 255])
# --- kaki: betis diteruskan ke atas (tersembunyi di balik kain) ---
K = I.copy(); ka = kaki.copy(); bar = kabur(I, 1)[590, 62:107].copy()
for y in range(470, 592):
    s = ss((592 - y) / 70); k0, k1 = 61 - 5 * s, 108 + 7 * s; u = (xx[0] - k0) / (k1 - k0); c = np.stack([np.interp(u * 44, np.arange(45), bar[:, i]) for i in range(3)], 1) * (1 - .35 * s); mm = ss((y - 583) / 8); K[y] = K[y] * mm + c * (1 - mm); ka[y] = np.clip(xx[0] - k0 + .5, 0, 1) * np.clip(k1 - xx[0] + .5, 0, 1) if y < 586 else ka[y]
kk = lebar(ka < .6, 2); kd = kabur(K * (~kk)[..., None], 1.5) / np.maximum(kabur((~kk).astype(np.float32), 1.5), 1e-3)[..., None]; g = kk & (kabur((~kk).astype(np.float32), 1.5) > .02); K[g] = .3 * K[g] + .7 * kd[g]
kaki_ = np.dstack([K, ka * 255])
# --- simpan 2x lebih besar (lanczos) supaya tetap tajam waktu diputar ---
import subprocess
def besar(v):
    v = v.astype(np.float32) / 255; al = v[..., 3:]; r = np.zeros_like(v[..., :3]); s = al[..., 0] > .02
    c = np.where(s[..., None], v[..., :3], 0); n = kabur(c * al, 2) / np.maximum(kabur(al, 2), 1e-4); c = np.where((al > .02), c, n)
    o = []
    for z in (c, np.repeat(al, 3, 2)): o.append(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{w}x{h}','-i','-','-vf','scale=iw*2:ih*2:flags=lanczos','-f','rawvideo','-pix_fmt','rgb48le','-'], input=(np.clip(z, 0, 1) * 65535).astype('<u2').tobytes(), capture_output=True, check=True).stdout, '<u2').reshape(h * 2, w * 2, 3) / 65535.)
    c, al = o; c = np.clip(c + .35 * (c - kabur(c, 1.4)), 0, 1); return (np.dstack([c, al[..., :1]]) * 255 + .5).astype(np.uint8)
P = {'badan': besar(badan), 'tangan': besar(tangan), 'kaki': besar(kaki_)}; np.savez_compressed(KE + 'bagian.npz', **P)
for n, v in P.items(): tulis(v.astype(np.float32), KE + n + '.png')
Y, X = np.mgrid[0:h * 2, 0:w * 2]; kot = np.where(((X // 16 + Y // 16) % 2)[..., None] > 0, 60., 235.); tl = lambda v: v[..., :3] * (v[..., 3:] / 255.) + kot * (1 - v[..., 3:] / 255.); tulis(np.concatenate([tl(P[n].astype(np.float32)) for n in P], 1), sys.argv[1])
