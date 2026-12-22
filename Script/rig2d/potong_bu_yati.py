"""Potong Bu Yati (gambar resmi di D, tampak samping menghadap kanan) jadi bagian rig: badan, tangan, kaki.
   Wajah diambil dari kepala besar di baris bawah supaya lebih tajam.   python potong_bu_yati.py <gambar-periksa.png>"""
import sys, json, subprocess, numpy as np; from dasar2d import *
AK = 'D:/Baget Animation Blender/01-Karakter/Bu-Yati/'; SUMBER = AK + '1-gambar/Bu Yati.png'; KE = AK + '3-rig/2d/'
B = baca(SUMBER)[..., :3].astype(np.float32); I = B[4:554, 534:720][:, ::-1].copy(); h, w = I.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
KAKI = [(59.5,480),(60.5,498),(59.5,507),(57,511),(53.5,517),(51.3,525),(51,532),(51,540),(53,541.5),(75,542),(90,543.5),(110,544),(130,543.5),(141,541.5),(143.3,538),(143,534),(142.5,530),(139,527),(130,524.5),(121,520.5),(114.5,518),(108,514),(101,509.5),(97,505),(96,499),(97.5,480)]
LENGAN = [(66,153),(55,161),(48,171),(43.5,181),(41.5,190),(42.5,205),(45,222),(47,238),(47.8,247),(49.5,250),(52,249),(54.5,255),(57,264),(60,276),(66,290),(74,304),(80,315),(82.5,322),(82,332),(83,340),(85.5,352),(83.5,362),(83.3,367),(85,370),(88,370),(90,369),(91,375),(95,377.3),(98,374.5),(101,378.6),(106,378),(108,373.5),(110,375),(114,376),(118,371),(121.5,362),(125,361),(123,355),(121.5,345),(119,334),(114,323),(111,315),(109.5,300),(107,285),(105,272),(102,258),(99,248),(101.5,246.5),(103.8,245),(104.3,238),(104.8,225),(105.3,205),(105,190),(103,180),(99,169),(91,160),(80,153)]
def matte(J):
    """Lepas latar putih; kembalikan warna bersih + alpha."""
    k = 255 - J.min(2); luar = banjir(k < 13); a = np.where(lebar(luar, 4), np.clip((k - 9) / 60, 0, 1), 1); a[luar & ~lebar(~luar, 2)] = 0; F = np.clip((J - (1 - a[..., None]) * 253) / np.maximum(a[..., None], .06), 0, 255)
    inti = (a > .97) & ~lebar(luar, 2); s = kabur(inti.astype(np.float32), 1.5); t = kabur(F * inti[..., None], 1.5) / np.maximum(s, 1e-3)[..., None]; q = lebar(luar, 3) & (s > .02); F[q] = .45 * F[q] + .55 * t[q]; return F, a
F, a = matte(I); hem = np.interp(xx[0], [0,17,30,50,60,100,120,145,150,159,169,186], [480.5,481.5,485,487.6,488.6,489,487.8,486.8,487.8,485.8,483.6,482]); a = a * np.clip(hem[None] - yy + .3, 0, 1)
lengan, kaki = poligon(LENGAN, h, w), poligon(KAKI, h, w)
# --- badan tanpa tangan: blus, ikat pinggang, ujung blus dan rok diambil dari tampak belakang, terangnya disamakan ---
S = np.zeros_like(F); turun = 3.5 * (1 - ss((xx - 62) / 42)) * ss((yy - 300) / 36); sy_ = yy + 7 + turun; i0 = sy_.astype(int); fr = (sy_ - i0)[..., None]; kx_ = np.clip(xx + 1372, 0, B.shape[1] - 1).astype(int); S[:, 20:140] = (B[i0, kx_] * (1 - fr) + B[i0 + 1, kx_] * fr)[:, 20:140]; ada = np.zeros((h, w), bool); ada[:, 22:138] = True
lub = (lebar(lengan > .01, 4) | (lebar(lengan > .01, 8) & (xx > 85) & (yy > 175)) | (poligon([(62,322),(90,322),(90,362),(62,362)], h, w) > 0)) & (yy > 166) & ada
def rata(A, s, k=6): return kabur(A * s[..., None], k) / np.maximum(kabur(s.astype(np.float32), k), 1e-3)[..., None]
baik = (a > .95) & ~lub & ada & (yy > 160); g = np.clip(rata(F, baik) / np.maximum(rata(S, baik), 8), .6, 1.12); g = g.mean(2, keepdims=True) * .6 + g * .4; L = lub.copy(); G = g.copy(); G[L] = g[lebar(L, 3) & ~L].mean(0); y0, y1, x0, x1 = 150, 400, 20, 140; P, Q = G[y0:y1, x0:x1], L[y0:y1, x0:x1]
for _ in range(1500): r = (np.roll(P, 1, 0) + np.roll(P, -1, 0) + np.roll(P, 1, 1) + np.roll(P, -1, 1)) / 4; P[Q] = r[Q]
hl = (kabur(lub.astype(np.float32), 1.5) * lebar(lub, 2))[..., None]; hl = np.where(lub[..., None], np.maximum(hl, .0), hl); hl = ss((hl - .15) / .5); isi = F * (1 - hl) + np.clip(S * G, 0, 255) * hl
# --- kepala tajam: cari ukuran & posisi yang pas dengan kepala kecil ---
H = B[556:930, 895:1185].copy(); HF, Ha = matte(H); Hk = kabur(H, .8)
def ambil(A, y, x): y0 = np.clip(np.floor(y).astype(int), 0, A.shape[0] - 2); x0 = np.clip(np.floor(x).astype(int), 0, A.shape[1] - 2); fy, fx = np.clip(y - y0, 0, 1)[..., None], np.clip(x - x0, 0, 1)[..., None]; return (A[y0, x0] * (1 - fx) + A[y0, x0 + 1] * fx) * (1 - fy) + (A[y0 + 1, x0] * (1 - fx) + A[y0 + 1, x0 + 1] * fx) * fy
m = (a > .9) & (yy < 132); my, mx = yy[m], xx[m]; T = I[m]; biaya = lambda s, ty, tx: np.abs(ambil(Hk, my * s + ty, mx * s + tx) - T).mean()
b = min((biaya(s, ty, tx), s, ty, tx) for s in np.arange(1.55, 1.95, .05) for ty in range(-24, 25, 6) for tx in range(-24, 25, 6))
for lk in ((.02, 3), (.01, 1.5), (.005, .7), (.0025, .35)):
    while True:
        c = min((biaya(b[1] + i * lk[0], b[2] + j * lk[1], b[3] + k * lk[1]), b[1] + i * lk[0], b[2] + j * lk[1], b[3] + k * lk[1]) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1))
        if c[0] >= b[0] - 1e-6: break
        b = c
print('kepala: beda %.1f, ukuran %.3f, geser %.1f %.1f' % b)
# --- tangan & kaki ---
def tepi_bersih(A, m, kuat=.55):
    k = m < .6; s = kabur((~k).astype(np.float32), 1.4); t = kabur(A * (~k)[..., None], 1.4) / np.maximum(s, 1e-3)[..., None]; g = lebar(k, 2) & (s > .02); A = A.copy(); A[g] = (1 - kuat) * A[g] + kuat * t[g]; return A
tangan = np.dstack([tepi_bersih(F, lengan), lengan * 255])
K = F.copy(); ka = kaki.copy(); bar = kabur(I, 1)[494, 61:97].copy()
for y in range(380, 496):
    s = ss((496 - y) / 60); k0, k1 = 60 - 4 * s, 97.5 + 6 * s; u = (xx[0] - k0) / (k1 - k0); c = np.stack([np.interp(u * 35, np.arange(36), bar[:, i]) for i in range(3)], 1) * (1 - .4 * s); mm = ss((y - 488) / 7); K[y] = K[y] * mm + c * (1 - mm); ka[y] = np.clip(xx[0] - k0 + .5, 0, 1) * np.clip(k1 - xx[0] + .5, 0, 1)
kaki_ = np.dstack([tepi_bersih(K, ka), ka * 255])
# --- simpan 2x (lanczos) + kepala tajam ditempel ---
def besar(v, tajam=.4):
    v = v.astype(np.float32) / 255; al = v[..., 3:]; n = kabur(v[..., :3] * al, 2) / np.maximum(kabur(al, 2), 1e-4); c = np.where(al > .02, v[..., :3], n); o = []
    for z in (c, np.repeat(al, 3, 2)): o.append(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{w}x{h}','-i','-','-vf','scale=iw*2:ih*2:flags=lanczos','-f','rawvideo','-pix_fmt','rgb48le','-'], input=(np.clip(z, 0, 1) * 65535).astype('<u2').tobytes(), capture_output=True, check=True).stdout, '<u2').reshape(h * 2, w * 2, 3) / 65535.)
    c, al = o; c = np.clip(c + tajam * (c - kabur(c, 1.5)), 0, 1); return np.dstack([c, al[..., :1]]).astype(np.float32) * 255
badan = besar(np.dstack([isi, a * 255])); Y, X = (np.mgrid[0:2 * h, 0:2 * w].astype(np.float32) - .5) / 2; pre = np.dstack([HF * Ha[..., None], Ha * 255]); q = ambil(pre, Y * b[1] + b[2], X * b[1] + b[3]); q[..., :3] /= np.maximum(q[..., 3:] / 255, .02)
jarak = (X - 52) * .371 - (Y - 140) * .929; t = ss((jarak - 3) / 9)[..., None]; dal = lambda z: z * (z[..., 3:] / 255 if 0 else 1); rq, rb = q[..., 3:] / 255, badan[..., 3:] / 255; al = rb * (1 - t) + rq * t; badan = np.dstack([(badan[..., :3] * rb * (1 - t) + np.clip(q[..., :3], 0, 255) * rq * t) / np.maximum(al, .004), al * 255])
P = {'badan': badan, 'tangan': besar(tangan), 'kaki': besar(kaki_)}; P = {n: np.clip(v + .5, 0, 255).astype(np.uint8) for n, v in P.items()}; np.savez_compressed(KE + 'bagian.npz', **P)
for n, v in P.items(): tulis(v.astype(np.float32), KE + n + '.png')
json.dump({'nama': 'Bu Yati', 'tinggi': 534, 'tanah': 543, 'bahu': [75, 172], 'siku': [78, 258], 'pergelangan_tangan': [99, 322], 'pinggul': [95, 355], 'leher': [66, 140], 'pergelangan': [78, 508], 'tumit': [53, 541], 'ujung': [138, 542], 'garis_leher': [52, 140, .371, -.929], 'ujung_rok': 489, 'mata': [136.5, 99]}, open(KE + 'rangka.json', 'w'), indent=1)
Y, X = np.mgrid[0:h * 2, 0:w * 2]; kot = np.where(((X // 16 + Y // 16) % 2)[..., None] > 0, 90., 150.); tl = lambda v: v[..., :3] * (v[..., 3:] / 255.) + kot * (1 - v[..., 3:] / 255.); tulis(np.concatenate([tl(P[n].astype(np.float32)) for n in P], 1), sys.argv[1])
