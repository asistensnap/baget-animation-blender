# Bu Yati bicara dari suara apa saja. python buat_video.py <skala 1|2|4> <keluar.mp4> <gerak.json> [bingkai,...]
import sys, os, json, subprocess; SINI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SINI); GERAK = os.environ.get('GERAK') or sys.argv[3]; os.environ['GERAK'] = GERAK
from dasar import *; SP = SINI + '/bahan-bu-yati/'; from concurrent.futures import ProcessPoolExecutor
G = json.load(open(GERAK, encoding='utf-8')); FPS, N, SEG = G['fps'], G['n'], G['seg']; E = np.array(G['E'])
ss = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1)); lembut = lambda e, s: np.convolve(np.pad(e, 30, 'edge'), (lambda k: k / k.sum())(np.exp(-np.arange(-30, 31) ** 2 / 2 / s / s)), 'same')[30:-30]
# titik mulut: ujung kiri, ujung kanan, atas bibir atas, bawah bibir atas, atas bibir bawah, bawah bibir bawah, dagu
T = dict(tutup=[(205,288),(350,320),(283,263),(278,285),(278,287),(285,312),(270,438)], I=[(159,240),(401,290),(286,232),(281,245),(271,308),(271,330),(281,425)],
  E=[(155,265),(394,300),(277,235),(277,250),(262,370),(262,395),(282,445)], A=[(163,295),(380,300),(278,232),(278,247),(263,383),(263,405),(268,460)],
  O=[(227,335),(327,325),(285,246),(285,270),(275,381),(272,406),(275,466)], U=[(224,291),(341,316),(281,249),(281,271),(281,316),(281,341),(296,436)], R=[(199,271),(362,281),(282,236),(282,249),(277,336),(272,351),(282,431)])
def contoh(B, w, h, X, Y):
    X = np.clip(X, 0, w - 1.001); Y = np.clip(Y, 0, h - 1.001); x, y = X.astype(np.int32), Y.astype(np.int32); fx, fy = (X - x)[..., None], (Y - y)[..., None]; i = y * w + x
    k = lambda j: np.take(B, j, 0).astype(np.float32); a = k(i); a += (k(i + 1) - a) * fx; c = k(i + w); c += (k(i + w + 1) - c) * fx; a += (c - a) * fy; return a
def susun(C, L, D0, D, n, S, O):
    """Latar diam, tokoh bergerak. L = latar bersih + topeng. Kotak yang tidak bergerak cukup diambil sekali."""
    B, Lb = C.reshape(-1, 3), L.reshape(-1, 4); th, tw = 160, 144
    for y in range(0, H, th):
        for x in range(0, W, tw):
            i, j = y // n, x // n; a, c = i + th // n + 1, j + tw // n + 1; q0, q = D0[i:a, j:c], D[i:a, j:c]; P = besar(q, th, tw, n)[S // 2::S, S // 2::S]; o = contoh(B, W, H, P[..., 0], P[..., 1])
            if np.abs(q - q0).max() > .04:
                l = contoh(Lb, W, H, P[..., 0], P[..., 1]); m = 1 - l[..., 3:] / 255
                if m.max() > .004: Q = besar(q0, th, tw, n)[S // 2::S, S // 2::S]; o += m * (contoh(Lb, W, H, Q[..., 0], Q[..., 1])[..., :3] - l[..., :3])
            O[y // S:(y + th) // S, x // S:(x + tw) // S] = np.clip(o + .5, 0, 255)
def cepat(A, P, out, b=48):
    h, w = A.shape[:2]; B = A.reshape(-1, 3)
    for y in range(0, P.shape[0], b):
        q = P[y:y + b]; X = np.clip(q[..., 0], 0, w - 1.001); Y = np.clip(q[..., 1], 0, h - 1.001); x, yy = X.astype(np.int32), Y.astype(np.int32); fx, fy = (X - x)[..., None], (Y - yy)[..., None]; i = yy * w + x
        g = lambda k: np.take(B, k, 0).astype(np.float32)
        a = g(i); a += (g(i + 1) - a) * fx; c = g(i + w); c += (g(i + w + 1) - c) * fx; a += (c - a) * fy; a += .5; out[y:y + b] = np.clip(a, 0, 255)
SK = 3040 / 2576; T = {k: np.array(v, float) * SK + (480, 880) for k, v in T.items()}
JANGKAR = np.array([(-10,60),(60,60),(250,60),(308,150),(440,60),(580,150),(40,200),(35,330),(110,440),(560,250),(520,350),(430,470),(270,540),(120,540),(400,560),(-10,450),(640,400)], float) * SK + (480, 880)
KX, KY, KW, KH = 440, 880, 860, 720   # kotak wajah bawah
yk, xk = np.mgrid[0:KH, 0:KW].astype(np.float32); xk += KX; yk += KY
def halus(x, y, titik, geser, n=16):
    """Pelengkungan halus yang melewati semua titik; jangkar tidak bergerak."""
    P = np.vstack([titik, JANGKAR]); D = np.vstack([geser, np.zeros((len(JANGKAR), 2))]); r = np.linalg.norm(P[:, None] - P[None], axis=2); w = np.linalg.solve(np.sqrt(r * r + 900) * -1 + np.eye(len(P)) * 1e-3, D)
    gx, gy = np.meshgrid(np.arange(0, KW + n, n) + KX, np.arange(0, KH + n, n) + KY); k = -np.sqrt((gx[..., None] - P[:, 0]) ** 2 + (gy[..., None] - P[:, 1]) ** 2 + 900); return besar((k @ w), KH, KW, n)
def besar(g, h, w, n):
    y, x = np.arange(h) / n, np.arange(w) / n; yi, xi = y.astype(int), x.astype(int); fy, fx = (y - yi)[:, None, None].astype(np.float32), (x - xi)[None, :, None].astype(np.float32); g = g.astype(np.float32)
    A = g[yi] * (1 - fy) + g[yi + 1] * fy; return A[:, xi] * (1 - fx) + A[:, xi + 1] * fx
def topeng(): # wajah bawah: di bawah mata sampai leher
    a = ss((yk - 965 - 0.16 * (xk - 850)) / 55); d = np.sqrt(((xk - 835) / 360) ** 2 + ((yk - 1180) / 330) ** 2); return a * ss((1.0 - d) * 330 / 55)
SUMBER = {}
def siap():
    """Samakan badan tiap gambar dengan gambar dasar, lalu simpan wajah bawahnya (hasilnya disimpan di siap.npz)."""
    import os
    if os.path.exists(SP + 'siap.npz'): SUMBER.update({k: v.astype(np.float32) for k, v in np.load(SP + 'siap.npz').items()}); SUMBER['M'] = topeng()[..., None]; return
    D = np.load(SP + 'l_tutup.npy').copy(); D[60:260, 72:340] = bingkai(5.6)[60:260, 72:340]; SUMBER['D'] = D.astype(np.float32)
    kep = ss((1.0 - np.sqrt(((xk - 850) / 400) ** 2 + ((yk - 1010) / 400) ** 2)) * 400 / 90 + 1)[..., None]
    for n in T:
        V = np.load(SP + f'l_{n}.npy')
        if n != 'tutup':
            p, _, c = sejajar(D, V, (560, 1500, 1160, 2100)); u, v = xk - c[0], yk - c[1]; dx, dy = u * p[0] - v * p[1] + p[2], u * p[1] + v * p[0] + p[3]; V = ambil(V, xk + dx * (1 - kep[..., 0]), yk + dy * (1 - kep[..., 0]))
        else: V = V[KY:KY + KH, KX:KX + KW].astype(np.float32)
        SUMBER[n] = V
    SUMBER['merem'] = np.load(SP + 'l_merem.npy').astype(np.float32); SUMBER['M'] = topeng()[..., None]; np.savez(SP + 'siap.npz', **{k: np.clip(v, 0, 255).round().astype(np.uint8) for k, v in SUMBER.items() if k != 'M'})
def lihat(n, target):
    g = T[n] - target
    if np.abs(g).max() < 0.3: return SUMBER[n]
    d = halus(None, None, target, g); return ambil(SUMBER[n], xk - KX + d[..., 0], yk - KY + d[..., 1])
def mulut(i):
    k = next((k for k, g in enumerate(SEG) if g[1] <= i < g[2]), len(SEG) - 1); v, b, e, _ = SEG[k]; sebelum = SEG[k - 1][0] if k else v; sesudah = SEG[k + 1][0] if k + 1 < len(SEG) else v; buka1 = lambda k: T['tutup'] + (T[SEG[k][0]] - T['tutup']) * SEG[k][3]; ga = gz = buka1(k)
    j = i - b; w = 1.0; a, z = v, v
    if k and j == 0: a, w, ga = sebelum, 0.6, buka1(k - 1)
    elif k and j == 1 and e - b > 3: a, w, ga = sebelum, 0.88, buka1(k - 1)
    elif k + 1 < len(SEG) and i == e - 1 and e - b > 3: a, z, w, gz = v, sesudah, 0.2, buka1(k + 1)
    g = ga * (1 - w) + gz * w
    if (z if w > .5 else a) != 'tutup':  # rahang ikut keras suara
        s = np.clip((E[i] - 0.17) / 0.12, -1, 1) * 5; g = g + np.array([(0,0),(0,0),(0,-.25*s),(0,-.25*s),(0,s),(0,s),(0,.8*s)])
    if a == z: return lihat(z, g)
    buka = lambda k: T[k][4][1] - T[k][3][1]; Fa, Fz = lihat(a, g), lihat(z, g); pakai = (Fa if buka(a) > buka(z) else Fz) if .3 < w < .7 else (Fz if w > .5 else Fa)
    cx, cy = g[:6].mean(0); rx, ry = (g[1, 0] - g[0, 0]) / 2 + 34, (g[5, 1] - g[2, 1]) / 2 + 30; m = ss((1 - np.sqrt(((xk - cx) / rx) ** 2 + ((yk - cy) / ry) ** 2)) * ry / 24)[..., None]
    C = Fa * (1 - w) + Fz * w; return C + (pakai - C) * m
# --- gerak kepala, alis, kedip ---
t = np.arange(N) / FPS; e = lembut(E, 2.2); pelan = lembut(E, 9); r = np.random.default_rng(4); acak = lambda s: (lambda x: x / np.abs(x).max())(lembut(r.normal(size=N + 80), s)[40:40 + N])
aksen = np.clip((e - pelan) / 0.08, -1, 1.4)
def pegas(x, f=3.2, z=0.55):
    y = v = 0.0; o = []; w = 2 * np.pi * f
    for a in x:
        for _ in range(8): v += (w * w * (a - y) - 2 * z * w * v) / FPS / 8; y += v / FPS / 8
        o.append(y)
    return np.array(o)
T0 = 6.9 - np.abs((t % 13.8) - 6.9)   # gerak kepala dasar 6,9 detik, bolak-balik untuk suara panjang
kunci = lambda ts, vs: lembut(np.interp(T0, ts, vs), 3.0)
marah = np.clip(1.25 * lembut(E, 7) / max(lembut(E, 7).max(), 1e-3) - .2, 0, 1)   # makin keras, makin marah
HX = 11 * acak(13) + kunci([0, .7, 1.2, 1.9, 2.4, 3.1, 3.6, 4.2, 4.9, 5.3, 6.1, 6.6, 6.95], [-16, 6, 14, 2, -20, 10, -16, 18, -6, 14, -4, -12, -10]); HY = pegas(7 * aksen) + 7 * marah; HR = np.radians(.55 * acak(14) + kunci([0, 1.2, 2.3, 3.4, 4.3, 5.4, 6.6, 6.95], [-1.0, .9, -1.4, -.8, 1.3, .4, -1.0, -1.1]))
HS = 1 + .022 * marah + pegas(.008 * aksen); TOLEH = np.r_[HX[4:], [HX[-1]] * 4] * .42; ALIS = kunci([0, .4, 1.3, 1.5, 2.2, 3.3, 3.6, 4.2, 5.0, 6.1, 6.4, 6.95], [0, 5, 4, -4, -7, -5, 8, -3, -7, -4, 9, 5]) + pegas(-3 * aksen)
KEDIP = [max(0, min(range(max(0, int((c - .45) * FPS)), min(N, int((c + .45) * FPS))), key=lambda i: e[i], default=0)) / FPS for c in np.arange(1.3, N / FPS, 2.6)]
LAG = np.r_[HX[:3], HX[:-3]] - HX
def kedip(i):
    m = 0
    for k in KEDIP:
        j = i - round(k * FPS); m = max(m, {0: .45, 1: 1, 2: 1, 3: 1, 4: .7, 5: .35}.get(j, 0))
    return m
def bingkai_ke(i, S):
    if not SUMBER: siap()
    if 'L' not in SUMBER: z = np.load(SP + 'lapisan.npz'); SUMBER['D8'] = z['D']; SUMBER['D'] = z['D'].astype(np.float32); SUMBER['L'] = np.dstack([z['P'], z['a']])
    A = SUMBER['D8'].copy(); M = SUMBER['M']; q = SUMBER['D'][KY:KY + KH, KX:KX + KW]; A[KY:KY + KH, KX:KX + KW] = np.clip(q + (mulut(i) - q) * M, 0, 255); b = kedip(i)
    if b:
        x0, y0, x1, y1 = 600, 800, 1130, 1060; yy, xx = np.mgrid[y0:y1, x0:x1]; m = np.maximum(*[ss((1 - np.sqrt(((xx - cx) / 112) ** 2 + ((yy - cy) / 72) ** 2)) * 72 / 24) for cx, cy in ((752, 918), (999, 960))])
        if b < 1: m = m * np.maximum(*[(np.abs(xx - cx) < 124) * ss((cy - 44 + 80 * b + .17 * (xx - cx) - yy) / 7) for cx, cy in ((752, 918), (999, 960))])
        m = m[..., None]
        q = A[y0:y1, x0:x1].astype(np.float32); A[y0:y1, x0:x1] = q + (SUMBER['merem'][y0:y1, x0:x1] - q) * m
    n = 16; gx, gy = np.meshgrid(np.arange(0, W + 2 * n, n, dtype=np.float32), np.arange(0, H + 2 * n, n, dtype=np.float32))
    kam = 1.012 + .022 * ss(t[i] / 6.9); cx, cy = 780, 1150; x = (gx - cx) / kam + cx + 2.5 * np.sin(t[i] * 1.1); y = (gy - cy) / kam + cy + 2 * np.sin(t[i] * 1.7 + 1)
    # berat kepala: penuh di kepala, habis di leher dan latar
    d = np.maximum((1 - np.sqrt(((x - 850) / 410) ** 2 + ((y - 930) / 470) ** 2)) * 410, (1 - np.sqrt(((x - 945) / 215) ** 2 + ((y - 480) / 160) ** 2)) * 160); k = ss((d + 170) / 170); badan = ss((x - 230) / 200) * ss((1290 - x) / 160) * ss((y - 1180) / 260) * ss((1 - np.sqrt(((x - 660) / 560) ** 2 + ((y - 2050) / 900) ** 2)) * 560 / 200)
    px, py = 850, 1500; c, s = np.cos(-HR[i]), np.sin(-HR[i]); u, v = x - px - HX[i], y - py - HY[i]; X, Y = (u * c - v * s) / HS[i] + px, (u * s + v * c) / HS[i] + py
    nafas = np.sin(2 * np.pi * t[i] / 2.6); dx = (X - x) * k - badan * (1 - k) * (.28 * HX[i]); dy = (Y - y) * k + badan * (1 - k) * (2.6 * nafas - .25 * HY[i])
    dx += -LAG[i] * .9 * np.exp(-((x - 945) / 170) ** 2 - ((y - 420) / 120) ** 2)
    dx -= TOLEH[i] * np.exp(-((x - 850) / 250) ** 2 - ((y - 1010) / 260) ** 2)
    for ax, ay, sx in ((715, 850, 125), (1015, 885, 125)): dy += ALIS[i] * np.exp(-((x - ax) / sx) ** 2 - ((y - ay) / 42) ** 2)
    O = np.empty((H // S, W // S, 3), np.uint8); susun(A, SUMBER['L'], np.stack([x, y], -1).astype(np.float32), np.stack([x + dx, y + dy], -1).astype(np.float32), n, S, O); return O.tobytes()
def kerja(a): return bingkai_ke(*a)
if __name__ == '__main__':
    siap()
    S, out = int(sys.argv[1]), sys.argv[2]; daftar = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else range(N)
    masuk = ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W // S}x{H // S}', '-r', str(FPS), '-i', '-']
    cmd = ['ffmpeg', '-v', 'error', '-y'] + masuk + (['-vf', f'tile={min(len(daftar), 6)}x{-(-len(daftar) // 6)}', '-frames:v', '1', '-q:v', '2', out] if len(sys.argv) > 4 else ['-t', str(N / FPS), '-i', G['suara'], '-map', '0:v', '-map', '1:a', '-vf', 'unsharp=5:5:0.35:5:5:0,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', str(N / FPS), '-movflags', '+faststart', out])
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with ProcessPoolExecutor(3) as ex:
        for b in ex.map(kerja, [(i, S) for i in daftar], chunksize=4): p.stdin.write(b)
    p.stdin.close(); print('selesai', p.wait(), len(daftar), 'bingkai')
