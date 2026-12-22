"""Alin tampak samping (menghadap kanan): badan, tangan, kaki.  python potong_alin.py cek.png"""
import sys, os, json; from potong2d import *
AK = 'D:/Baget Animation Blender/01-Karakter/Alin/'; KE = AK + '3-rig/2d/'; os.makedirs(KE, exist_ok=True); B = baca(AK + '1-gambar/Alin.png')[..., :3].astype(np.float32); I = B[10:620, 543:703].copy(); h, w = I.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
LENGAN = [(84,150),(72,153),(62,163),(56,180),(54,200),(56,228),(61,255),(65,280),(70,300),(76.5,312),(79,327),(81.5,330),(81,345),(81,366),(85,368.5),(88,373),(92,376),(97,378.5),(101,377.5),(107,375),(109,360),(113,359.5),(112,350),(110,337),(106,326),(106,314),(101,290),(97.5,262),(99,240),(101,205),(100,178),(96,160)]
KAKI = [(62,284),(50,308),(51,333),(56,343),(62,352),(66,380),(69,405),(70,420),(66.5,429),(68,434),(63,445),(56.5,462),(55,480),(56,505),(59,535),(61.5,553),(64.5,556),(64.5,563),(60.5,575),(61,586),(58,590),(58,597),(61,599.5),(80,600.5),(110,603.5),(130,604.5),(142,603),(145,598),(143.5,592),(142.5,587.5),(136,586),(125,582),(112,573),(104,567),(97,560),(93.5,555),(91.5,553),(92.5,530),(97,490),(103,450),(109,428),(113,418),(120,385),(126,340),(127,306),(122,284)]
tr = (yy > 145) & (yy < 330) & (xx > 48) & (I[..., 0] > 200) | ((yy > 215) & (yy < 330)); RIM = (238, 190, 140); F, a = matte(I, terang=tr, mata=(yy < 140), rim=RIM); lengan, kaki = poligon(LENGAN, h, w), poligon(KAKI, h, w); ujung = np.interp(xx[0], [0, 50, 70, 100, 136, 160], [299.5, 299.5, 301, 303.5, 305.5, 305.5])[None]
# sweater di balik tangan: tekstur rajut dari tampak depan
S = np.zeros_like(F); S[:300, 40:125] = B[14:314, 153:238]; S[:196] = S[np.clip(391 - np.arange(196), 196, 299)]; S[300:] = S[299]; lub = lebar(lengan > .01, 4) & (yy > 166) & (yy < ujung + 1); ada = (xx >= 41) & (xx < 124)
r = lambda A, s, k=6: kabur(A * s[..., None], k) / np.maximum(kabur(s.astype(np.float32), k), 1e-3)[..., None]
baik = (a > .95) & ~lebar(lengan > .01, 4) & ada & (yy > 175) & (yy < 296) & (F.min(2) > 140); T = r(F, baik, 5); isi = lub | ((kabur(baik.astype(np.float32), 5) < .02) & (yy > 150) & (yy < 306)); T[isi] = F[baik].mean(0)
P, Q = T[150:310, 40:126], isi[150:310, 40:126]
for _ in range(1500): z = (np.roll(P, 1, 0) + np.roll(P, -1, 0) + np.roll(P, 1, 1) + np.roll(P, -1, 1)) / 4; P[Q] = z[Q]
G = np.clip(T + (S - kabur(S, 6)) * 1.0, 0, 255); hl = ss((kabur(lub.astype(np.float32), 1.5)[..., None] - .15) / .5); isi_ = F * (1 - hl) + G * hl; ba = a * np.clip(ujung - yy + .5, 0, 1); badan = np.dstack([isi_, ba * 255])
biru = kabur(((F[..., 2] > F[..., 0] - 4) & (yy > 305)).astype(np.float32), .5); lengan_ = np.minimum(lengan, np.maximum(a, lebar(lengan > .5, 1) * (a > .9))) * np.clip(1.3 - 1.6 * biru, 0, 1); tangan = np.dstack([tepi_bersih(F, lengan_), lengan_ * 255])
# celana di balik tangan
K = F.copy(); t = lebar(lengan > .01, 7)
for y in range(int(ujung.min()), 386):
    b = np.nonzero(t[y])[0]
    if len(b): x0, x1 = max(b[0], 58), min(b[-1], 119); u = np.clip((xx[0] - x0) / (x1 - x0), 0, 1)[:, None]; k0, k1 = K[y, x0 - 5:x0 - 1].mean(0), K[y, x1 + 1:x1 + 4].mean(0); K[y, x0:x1 + 1] = (k0 * (1 - u) + k1 * u)[x0:x1 + 1]
z = kabur(K, 2.5); d = K[np.clip(yy + 84, 0, h - 1).astype(int), np.clip(xx - 8, 0, w - 1).astype(int)]; d = d - kabur(d, 3); d = np.clip(d, -7, 7) * ss((9 - np.abs(kabur(np.abs(d), 1.5))) / 5); m = ss((kabur((t & (yy > ujung)).astype(np.float32), 1.5) - .15) / .5)[..., None]; K = K * (1 - m) + (z + d * .8) * m
for y in range(270, 312): s = K[312 + (312 - y) % 24]; m = ss((ujung[0] + 5 - y) / 4)[:, None]; K[y] = K[y] * (1 - m) + s * m * .9
g = K.mean(2, keepdims=True); rj = K[395:425, 74:104].mean((0, 1)); m = (kabur(t.astype(np.float32), 2) * ss((420 - yy) / 20))[..., None]; K = K * (1 - m) + g * rj / rj.mean() * m
kaki_ = np.dstack([tepi_bersih(K, kaki, .4), kaki * 255])
H = B[630:941, 905:1165]; HF, Ha = matte(H, terang=np.zeros(H.shape[:2], bool), rim=RIM); s, ty, tx = cocokkan(H, I, (a > .9) & (yy < 125)); P = {'badan': besar(badan), 'tangan': besar(tangan), 'kaki': besar(kaki_)}
Y, X = (np.mgrid[0:2 * h, 0:2 * w].astype(np.float32) - .5) / 2; q = ambil(np.dstack([HF * Ha[..., None], Ha * 255]), Y * s + ty, X * s + tx); q[..., :3] /= np.maximum(q[..., 3:] / 255, .02); batas = 132 + 0 * X; t = ss((batas - Y + 10 * ss((X - 95) / 20)) / 14)[..., None]; b = P['badan']; rq, rb = q[..., 3:] / 255, b[..., 3:] / 255; al = rb * (1 - t) + rq * t; P['badan'] = np.dstack([(b[..., :3] * rb * (1 - t) + np.clip(q[..., :3], 0, 255) * rq * t) / np.maximum(al, .004), al * 255])
P = {n: np.clip(v + .5, 0, 255).astype(np.uint8) for n, v in P.items()}; np.savez_compressed(KE + 'bagian.npz', **P); periksa([v.astype(np.float32) for v in P.values()], sys.argv[1])
json.dump({'nama': 'Alin', 'tinggi': 594, 'tanah': 604, 'bahu': [80, 172], 'siku': [80, 248], 'pergelangan_tangan': [93, 328], 'pinggul': [88, 318], 'lutut': [87, 437], 'pergelangan': [76, 565], 'tumit': [60, 600], 'ujung': [142, 602], 'leher': [92, 140], 'mata': [128, 82]}, open(KE + 'rangka.json', 'w'), indent=1)
