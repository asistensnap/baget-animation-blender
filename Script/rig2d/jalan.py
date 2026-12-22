"""Rig 2D: jalan tampak samping. Satu putaran = 2 langkah. Kaki yang menapak diam di tanah (tidak meluncur).
   python jalan.py film  <latar.png> <keluar.mp4> [ukuran 1|2|3] [bingkai,bingkai,...]
   python jalan.py hijau <keluar.mp4>            -> jalan di tempat, latar hijau, bisa diulang terus (untuk CapCut)"""
import sys, os, json, subprocess, tempfile, numpy as np
from concurrent.futures import ProcessPoolExecutor
from dasar2d import baca, kabur, ss, tulis
RIG = os.environ.get('RIG', 'D:/Baget Animation Blender/01-Karakter/Bu-Yati/3-rig/2d/')
FPS, PUTAR, SUB = 60, 52, 6            # 60 gambar/detik; 52 bingkai per putaran (0,87 detik); SUB = contoh untuk buram gerak
S0, MAJU = 1.36, 4.0                   # besar karakter di layar; maju tepat 4 px per bingkai supaya mulus
TAPAK = .58; LAJU = MAJU * PUTAR / S0; A = LAJU * TAPAK / 2   # bagian waktu menapak, maju per putaran, setengah langkah
J = json.load(open(RIG + 'rangka.json')); Z = {}
def bagian():
    if not Z:
        for n, v in np.load(RIG + 'bagian.npz').items(): v = v.astype(np.float32) / 255; Z[n] = np.dstack([v[..., :3] * v[..., 3:], v[..., 3]])
    return Z
def ambil(T, x, y):
    """Contoh gambar (skala 2x) di titik gambar asli x,y."""
    if hasattr(T, 'ambil'): return T.ambil(x, y)
    H, W = T.shape[:2]; x = x * 2 + .5; y = y * 2 + .5; d = (x > 0) & (y > 0) & (x < W - 1.01) & (y < H - 1.01); o = np.zeros(x.shape + (T.shape[2],), np.float32); x, y = x[d], y[d]; i, j = x.astype(np.int32), y.astype(np.int32); fx, fy = (x - i)[:, None], (y - j)[:, None]; R = T.reshape(-1, T.shape[2]); k = j * W + i
    o[d] = (R[k] * (1 - fx) + R[k + 1] * fx) * (1 - fy) + (R[k + W] * (1 - fx) + R[k + W + 1] * fx) * fy; return o
G = lambda x, y, cx, cy, r: np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * r * r))
cosp = lambda p: np.cos(2 * np.pi * p)
def halus(f, X, Y, k=4):
    """Hitung lengkungan di kisi jarang lalu haluskan ke semua piksel (jauh lebih cepat, hasil sama)."""
    xs, ys = X[0], Y[:, 0]; nx, ny = max(2, len(xs) // k + 2), max(2, len(ys) // k + 2); cx, cy = np.linspace(xs[0], xs[-1], nx, dtype=np.float32), np.linspace(ys[0], ys[-1], ny, dtype=np.float32)
    def mat(v, c): t = np.clip((v - c[0]) / (c[1] - c[0]), 0, len(c) - 1.001); i = t.astype(int); M = np.zeros((len(v), len(c)), np.float32); r = np.arange(len(v)); M[r, i] = 1 - (t - i); M[r, i + 1] = t - i; return M
    Mx, My = mat(xs, cx).T, mat(ys, cy); gx, gy = np.meshgrid(cx, cy); return [My @ q.astype(np.float32) @ Mx for q in f(gx, gy)]
def putar(x, y, cx, cy, a): c, s = np.cos(a), np.sin(a); return cx + c * (x - cx) - s * (y - cy), cy + s * (x - cx) + c * (y - cy)
def jarak_lengan(x, y, sendi, a, e, h, R):
    """1 di dekat lengan yang sudah berpose, 0 jauh darinya (mencegah tangan tergambar dobel)."""
    b, s, p, u = sendi; s1 = putar(*s, *b, a); p1 = putar(*putar(*p, *s, e), *b, a); u1 = putar(*putar(*putar(*u, *p, h), *s, e), *b, a); T = (b, s1, p1, u1); d = 1e9
    for (ax, ay), (bx, by) in zip(T, T[1:]): dx, dy = bx - ax, by - ay; t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1); d = np.minimum(d, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return np.clip((R - d) / 5, 0, 1)
# ---------- kaki ----------
PX, PY = J['pergelangan']; HX, HY = J['tumit']; UX, UY = J['ujung']; d2r = np.pi / 180
def tapak(p):
    """Fase menapak: posisi pergelangan dan sudut sepatu (positif = ujung turun)."""
    geser = A - LAJU * p
    if p < .13: a = -20 * (1 - ss(p / .13)) * d2r; x, y = putar(PX, PY, HX, HY, a)
    elif p < .32: a = 0.; x, y = PX, PY
    else: a = 33 * ss((p - .32) / (TAPAK - .32) * .80) / ss(.80) * d2r; x, y = putar(PX, PY, UX, UY, a)
    return np.array([x + geser, y, a])
def kaki(p):
    p = p % 1
    if p <= TAPAK: return tapak(p)
    e = 1e-3; P0, P1 = tapak(TAPAK), tapak(0.); V0, V1 = (P0 - tapak(TAPAK - e)) / e, (tapak(e) - P1) / e; L = 1 - TAPAK; t = (p - TAPAK) / L; V1 = np.array([V1[0], V1[1] * .3, 0]); V0 = np.array([V0[0], V0[1] * .8, V0[2] * .6])
    q = (2 * t**3 - 3 * t**2 + 1) * P0 + (t**3 - 2 * t**2 + t) * L * V0 + (-2 * t**3 + 3 * t**2) * P1 + (t**3 - t**2) * L * V1; q[1] -= 11 * np.sin(np.pi * t) ** 2; return q
def sikap(p):
    """Semua sendi pada fase p (kaki dekat mulai menapak di p = 0)."""
    k1, k2 = kaki(p), kaki(p + .5); o1, o2 = k1[0] - PX, k2[0] - PX; lag = lambda d: ((kaki(p - d)[0] - PX) / A, (kaki(p + .5 - d)[0] - PX) / A); a, b = lag(.045); dua = lambda d: cosp(2 * (p - d))
    maju = lambda a: -a * d2r; sinp = lambda q: np.sin(2 * np.pi * q)
    return dict(k1=k1, k2=k2, o1=o1, o2=o2, naik=5.4 * dua(.07), badan=(3.2 + 1.5 * dua(.055)) * d2r, kepala=(-2.2 - 2.4 * dua(.13)) * d2r, kx=1.6 * dua(.17), ky=1.5 * dua(.15),
        t1=maju(-4 - 24 * cosp(p - .03)), s1=maju(9 + 17 * (1 - cosp(p - .12)) / 2), h1=maju(-9 * sinp(p - .08)), t2=maju(0 + 21 * cosp(p - .03)), s2=maju(8 + 20 * (1 + cosp(p - .12)) / 2), h2=maju(9 * sinp(p - .08)),
        bx=-4.2 * cosp(p - .03), depan=max(a, b), belakang=-min(a, b), d1=a, goyang=3.0 * dua(.16), sanggul=2.4 * dua(.21), rok=3.2 * cosp(p - .12), p=p)
def gambar(sk, x, y, kedip=0.):
    """Susun karakter di titik-titik (x, y) koordinat gambar asli; keluar RGBA premultiplied."""
    B = bagian(); by = sk['naik']; bhx, bhy = J['bahu']; sx, sy = J['siku']; wx, wy = J['pergelangan_tangan']; px, py = J['pinggul']; nx, ny = J['leher']; gx, gy, ga, gb = J['garis_leher']; bawah = J['ujung_rok']
    O = np.zeros(x.shape + (4,), np.float32)
    def tumpuk(L): nonlocal O; O = L + O * (1 - L[..., 3:])
    def sub(cek, f):                                   # hitung hanya di kotak yang perlu
        yy, xx = np.nonzero(cek); 
        if len(yy) == 0: return
        s = np.s_[yy.min():yy.max() + 1, xx.min():xx.max() + 1]; L = f(x[s], y[s]); O[s] = L + O[s] * (1 - L[..., 3:])
    # bahu ikut condong badan
    sbx, sby = putar(bhx, bhy, px, py, sk['badan'])
    def tangan(tx, ty, a, e, h, gelap):
        def peta(X, Y):
            qx, qy = X - tx, Y - ty
            for _ in range(6):
                w1 = ss((qy - 156) / 48); w2 = ss((qy + .25 * (qx - sx) - 238) / 44); u, v = putar(X - tx, Y - ty, bhx, bhy, -a * w1); u, v = putar(u, v, sx, sy, -e * w2); qx, qy = putar(u, v, wx, wy, -h * ss((qy - 306) / 34))
            return qx, qy, jarak_lengan(X - tx, Y - ty, ((bhx, bhy), (sx, sy), (wx, wy), (wx + 6, wy + 48)), a, e, h, 58)
        def f(X, Y): qx, qy, m = halus(peta, X, Y); L = ambil(B['tangan'], qx, qy); L *= m[..., None]; return L * np.array([*gelap, 1], np.float32)
        return f
    def betis(k, gelap, dy=0., dx=0.):
        kx, ky, a = k; m = np.arctan2(-(kx - PX) * .8, 170)
        def peta(X, Y):
            U, V = X - dx - kx + PX, Y - dy - ky + PY; qx, qy = U, V
            for _ in range(5): w = ss((qy - 484) / 26); qx, qy = putar(U, V, PX, PY, -(m * (1 - w) * -1 + a * w))
            return qx, qy
        def f(X, Y): return ambil(B['kaki'], *halus(peta, X, Y)) * np.array([*gelap, 1], np.float32)
        return f
    jauh = (.80, .74, .72)
    sub((y > 120) & (y < 430), tangan(sbx - bhx + 9 - sk['bx'], sby - bhy + by - 2, sk['t2'], sk['s2'], sk['h2'], jauh))
    kk = (y > 400) & (x > 0) & (x < 205); sub(kk, betis(sk['k2'], (.74, .70, .69), -5, 5)); sub(kk, betis(sk['k1'], (1, 1, 1)))
    def peta_tubuh(X, Y):
        qx, qy = X, Y - by; dp, bl = sk['depan'], sk['belakang']
        for _ in range(4):
            wb = ss((400 - qy) / 90); wk = ss(((qx - gx) * ga + (qy - gy) * gb) / 20); v = np.clip((qy - 362) / (bawah - 362), 0, 1.1); v = v * v * (3 - 2 * np.minimum(v, 1)) * .5 + v * .5
            ux, uy = putar(qx, qy, px, py, sk['badan']); ux, uy = (ux - qx) * wb, (uy - qy) * wb; hx, hy = putar(qx, qy, nx, ny, sk['kepala']); ux += (hx - qx + sk['kx']) * wk; uy += (hy - qy + sk['ky']) * wk
            uy += sk['goyang'] * (.75 * G(qx, qy, 148, 212, 26) + 1.0 * G(qx, qy, 152, 300, 42) + .8 * G(qx, qy, 28, 305, 36)); g = G(qx, qy, 42, 40, 30); ux += -.9 * sk['sanggul'] * g; uy += sk['sanggul'] * g
            ux += sk['rok'] * .55 * G(qx, qy, 30, 352, 34) - sk['rok'] * .4 * G(qx, qy, 160, 350, 34)
            ux += v * 3.2 * cosp(2 * (sk['p'] - .12) - .22 * v); ux += v * (18 * (dp - .42) * ss((qx - 82) / 84) - 18 * (bl - .42) * ss((96 - qx) / 78)); uy += v * (-6 * max(dp - .3, 0) * ss((qx - 100) / 70) - 8 * max(bl - .3, 0) * ss((84 - qx) / 70))
            qx, qy = X - ux, Y - by - uy
        # lipatan rok mengikuti kaki
        v = np.clip((qy - 372) / (bawah - 372), 0, 1) * (qy > 358); xn = 90 + v * sk['o1'] * .85; l = xn - 44 * np.tanh(sk['d1'] * 1.6); t = 1 + v * (.24 * np.exp(-((qx - xn) / 24) ** 2) - .38 * min(1, abs(sk['d1']) * 1.3) * np.exp(-((qx - l) / 17) ** 2))
        # bayangan tangan di badan
        ax = 75 + 28 * np.sin(-sk['t1'] + .15) * np.clip((qy - 172) / 100, 0, 2.0); t = t * (1 - .20 * np.exp(-((qx - ax - 14) / 26) ** 2) * ss((qy - 185) / 40) * ss((385 - qy) / 40)); return qx, qy, t
    def tubuh(X, Y):
        qx, qy, t = halus(peta_tubuh, X, Y)
        if sk.get('mulut', 0) > .05: from sisi import mulut_sisi, MULUT; L = mulut_sisi(B['badan'], qx, qy, sk['mulut'], MULUT['Bu-Yati'])
        else: L = ambil(B['badan'], qx, qy)
        L[..., :3] *= t[..., None]
        if kedip > 0:
            ex, ey = J['mata']; r = ((qx - ex + 1.5) / 7.5) ** 2 + ((qy - ey) / 5.6) ** 2; m = np.clip((1.15 - r) * 3, 0, 1) * np.clip((ey - 6 + 12 * kedip - qy) / 1.2, 0, 1) * L[..., 3]; kul = np.zeros_like(L); kul[..., :3] = B['badan'][176:188, 246:258, :3].mean((0, 1)) * (1 - .10 * np.clip((ey - qy) / 6, 0, 1))[..., None]; garis = np.exp(-((qy - (ey - 5.5 + 11 * kedip)) / .9) ** 2) * (r < 1.1); c = kul[..., :3] * (1 - .6 * garis[..., None]); L[..., :3] = L[..., :3] * (1 - m[..., None]) + c * m[..., None]
        return L
    sub((y < 512) & (x > -30) & (x < 225), tubuh)
    sub((y > 135) & (y < 430), tangan(sbx - bhx + sk['bx'], sby - bhy + by, sk['t1'], sk['s1'], sk['h1'], (1, 1, 1))); return O
XA, XB, YA, YB = -45, 260, -8, 556           # kotak karakter (px gambar)
def karakter(f, S, akar, tanah, kedip):
    """Karakter + buram gerak. akar(f) = x tengah badan di layar; keluar (gambar, x0, y0)."""
    x0 = int(np.floor(akar(f) + (XA - 93) * S)); y0 = int(np.floor(tanah + (YA - J['tanah']) * S)); W, H = int((XB - XA) * S), int((YB - YA) * S); gy, gx = np.mgrid[0:H, 0:W].astype(np.float32); O = 0
    for i in range(SUB): t = f + (i - (SUB - 1) / 2) / SUB * .9; O = O + gambar(sikap(t / PUTAR), ((gx + x0 - akar(t)) / S + 93).astype(np.float32), ((gy + y0 - tanah) / S + J['tanah']).astype(np.float32), kedip(f))
    return O / SUB, x0, y0
def tempel(C, O, x0, y0):
    H, W = C.shape[:2]; a, b, c, d = max(0, y0), min(H, y0 + O.shape[0]), max(0, x0), min(W, x0 + O.shape[1])
    if b > a and d > c: o = O[a - y0:b - y0, c - x0:d - x0]; C[a:b, c:d] = o[..., :3] * 255 + C[a:b, c:d] * (1 - o[..., 3:])
def kedip_di(L): return lambda f: max([0] + [float(np.interp(f - k, [-6, -2, 2, 8], [0, 1, 1, 0])) for k in L])
# ---------- film ----------
W0, H0, LB, N, MULAI, KEDIP = 1920, 1080, 1.60, 440, -130, (150, 330)
TANAH = 1046; akar = lambda t, u=1: (MULAI + (MAJU - .5) * t) / u          # latar bergeser 0,5 px, karakter maju 4 px terhadap tanah
def warna(O): yk = np.linspace(0, 1, O.shape[0], dtype=np.float32)[:, None, None]; O[..., :3] *= np.array([1.0, .955, .90], np.float32) * (1.02 - .13 * yk); return np.clip(O * 255 + .5, 0, 255).astype(np.uint8)
def satu(arg): f, u, tmp = arg; O, x0, y0 = karakter(f, S0 / u, lambda t: akar(t, u), TANAH / u, kedip_di(KEDIP)); np.savez(f'{tmp}/s{f}.npz', O=warna(O), x=x0, y=y0)
def perlu(L): """Gambar mana yang harus dibuat: satu putaran + bingkai kedip."""; return sorted({kunci(f) for f in L})
def kunci(f): return f if kedip_di(KEDIP)(f) > 0 else f % PUTAR
def film(arg):
    tmp, u, daftar, sem = arg; D = np.load(tmp + '/l.npy', mmap_mode='r'); W, H = W0 // u, H0 // u; S = S0 / u; tanah = TANAH / u; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); vin = (1 - .20 * ss((np.hypot((X / W - .5) * 1.15, Y / H - .5) - .35) / .45))[..., None]; hasil = []; jalan = open(sem, 'wb') if sem else None; ya = int(tanah - 60 / u); yy, xx = Y[ya:], X[ya:]; simpan = {}
    e = lambda cx, cy, rx, ry, k: k * np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
    for f in daftar:
        g = int(round((8 + f) / u)); C = D[:, g:g + 2 * W:2].astype(np.float32); ax = akar(f, u); sk = sikap(f / PUTAR)
        s = 1 - (1 - e(ax + 4 * S, tanah - 3 * S, 112 * S, 9 * S, .52)) * (1 - e(ax - 40 * S, tanah + 1 * S, 150 * S, 12 * S, .20))
        for k, dy, dx in ((sk['k1'], 0, 0), (sk['k2'], -5, 5)): lift = max(0, PY - k[1]) + abs(k[2]) * 25; s = 1 - (1 - s) * (1 - e(ax + (k[0] + 18 - 93 + dx) * S, tanah + (dy * .9 + 1) * S, 50 * S, 5 * S, .80 * np.exp(-lift / 16)))
        C[ya:] *= (1 - s[..., None] * np.array([.92, .95, 1.0], np.float32)); q = kunci(f)
        if q not in simpan: z = np.load(f'{tmp}/s{q}.npz'); simpan[q] = (z['O'].astype(np.float32) / 255, int(z['x']), int(z['y']))
        O, x0, y0 = simpan[q]; tempel(C, O, x0 + int(round((MAJU - .5) * (f - q) / u)), y0); r = np.clip(C * vin + .5, 0, 255).astype(np.uint8)
        if jalan: jalan.write(r.tobytes())
        else: hasil.append(r)
    if jalan: jalan.close()
    return sem or hasil
def hijau(arg):
    daftar, sem = arg; S = 1.75; W, H = 1080, 1080; j = open(sem, 'wb')
    for f in daftar: C = np.empty((H, W, 3), np.float32); C[:] = (0, 200, 60); O, x0, y0 = karakter(f, S, lambda t: 500., 1035., kedip_di((80,))); tempel(C, O, x0, y0); j.write(np.clip(C + .5, 0, 255).astype(np.uint8).tobytes())
    j.close(); return sem
def tulis_video(sem, W, H, ke): 
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','17','-preset','medium','-movflags','+faststart',ke], stdin=subprocess.PIPE)
    for s in sem:
        with open(s, 'rb') as h:
            while (b := h.read(1 << 24)): p.stdin.write(b)
        os.remove(s)
    p.stdin.close(); assert p.wait() == 0
if __name__ == '__main__':
    tmp = tempfile.mkdtemp(); bagi = lambda L, n: [L[i * len(L) // n:(i + 1) * len(L) // n] for i in range(n)]
    if sys.argv[1] == 'film':
        lt, ke = sys.argv[2:4]; u = int(sys.argv[4]) if len(sys.argv) > 4 else 1; pilih = [int(v) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else None; w = round(1344 * LB / u) * 2; h = round(768 * LB / u)
        d = subprocess.run(['ffmpeg','-v','error','-i',lt,'-vf',f'scale={w}:{h}:flags=lanczos,unsharp=9:5:0.5:9:5:0','-f','rawvideo','-pix_fmt','rgb24','-'], capture_output=True, check=True).stdout; np.save(tmp + '/l.npy', np.frombuffer(d, np.uint8).reshape(h, w, 3)[h - H0 // u:])
        with ProcessPoolExecutor(4) as ex:
            list(ex.map(satu, [(f, u, tmp) for f in perlu(pilih or range(N))]))
            if pilih: r = film((tmp, u, pilih, None)); k = min(4, len(r)); tulis(np.concatenate([np.concatenate(r[i:i + k], 1) for i in range(0, len(r) - len(r) % k, k)], 0).astype(np.float32), ke)
            else: s = list(ex.map(film, [(tmp, u, L, f'{tmp}/{i}.raw') for i, L in enumerate(bagi(list(range(N)), 8))])); tulis_video(s, W0 // u, H0 // u, ke)
        for f in os.listdir(tmp): os.remove(tmp + '/' + f)
    else:
        with ProcessPoolExecutor(4) as ex: s = list(ex.map(hijau, [(L, f'{tmp}/{i}.raw') for i, L in enumerate(bagi(list(range(PUTAR * 3)), 8))]))
        tulis_video(s, 1080, 1080, sys.argv[2])
    os.rmdir(tmp)
