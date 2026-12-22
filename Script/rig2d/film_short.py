"""Film pendek tegak 1080x1920: Bu Yati & Alin berdialog. Kamera zoom, geser, dan ganti tokoh mengikuti suara.
   python film_short.py <waktu.json> <latar.npz> <keluar.mp4>                 -> film penuh
   python film_short.py <waktu.json> <latar.npz> <cek.png> 1.0,3.5,...  [kecil]  -> lembar contoh"""
import sys, os; os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import json, subprocess, tempfile, numpy as np
from concurrent.futures import ProcessPoolExecutor
from dasar2d import ss, kabur, tulis
import jalan as J, sisi as SI, wajah as WJ
from cepat import Tekstur
J.Z.update({n: Tekstur(v, 2, .5) for n, v in np.load(J.RIG + 'bagian.npz').items()})
W, H, FPS = 1080, 1920, int(os.environ.get('FPS', 60)); KEC = 1; d2r = np.pi / 180; m_ = lambda a: -a * d2r
WK = json.load(open(sys.argv[1], encoding='utf-8')) if len(sys.argv) > 2 and sys.argv[1].endswith('.json') else None
L = {b['id']: b for b in WK['baris']}; HZ = 240; NT = int(WK['total'] * HZ) + HZ; TT = np.arange(NT) / HZ
def lembut(x, s): r = int(4 * s * HZ) + 1; k = np.exp(-(np.arange(-r, r + 1) / HZ) ** 2 / 2 / s / s); return np.convolve(np.pad(x, r, 'edge'), k / k.sum(), 'valid')
def jalur(K, t):
    """Nilai di antara titik-titik kunci, melambat di tiap titik (gerak alami)."""
    K = sorted(K); T = [k[0] for k in K]
    if t <= T[0]: return K[0][1]
    if t >= T[-1]: return K[-1][1]
    i = int(np.searchsorted(T, t, 'right')) - 1; a, b = K[i], K[i + 1]; return a[1] + (b[1] - a[1]) * float(ss((t - a[0]) / max(b[0] - a[0], 1e-6)))
# ---------- suara -> mulut dan tenaga ----------
def lagu(siapa):
    V = np.zeros((5, NT)); tutup = np.ones(NT); E = np.interp(TT, np.arange(len(WK['E'][siapa])) / WK['fps'], WK['E'][siapa]); e = lembut(E, .03); ref = max(np.percentile(e[e > .02], 85), .02) if (e > .02).any() else 1.; amp = np.clip(.60 + .48 * e / ref, .6, 1.2)
    for b in WK['baris']:
        if b['siapa'] != siapa: continue
        h = b['huruf']
        for i, (c, a, z) in enumerate(h):
            vok = next((x[0] for x in h[i + 1:i + 3] if x[0] in 'aiueoé'), None) or next((x[0] for x in h[max(0, i - 2):i][::-1] if x[0] in 'aiueoé'), 'e'); s = (TT >= a - .05) & (TT < z - .05)
            if c in 'aiueoé': v = np.array(WJ.BUNYI[c]) * min(1.1, .66 + (z - a) * 2.4)
            elif c in 'mbp': v = np.zeros(5); tutup *= 1 - np.exp(-((TT - ((a + z) / 2 - .03)) / .030) ** 2)
            elif c in 'szcjfvy': v = .6 * np.array(WJ.BUNYI['s']) + .35 * np.array(WJ.BUNYI[vok])
            elif c == 'w': v = np.array(WJ.BUNYI['u']) * .8
            else: v = .5 * np.array(WJ.BUNYI[vok]) + .25 * np.array(WJ.BUNYI['k'])
            V[:, s] = v[:, None]
    V = np.array([lembut(v, .026) for v in V]); V[:3] *= amp * tutup; return V, e / ref
def pegas(x, f=3.0, z=.5):
    y = v = 0.; o = np.empty(len(x)); w = 2 * np.pi * f
    for i, a in enumerate(x): v += (w * w * (a - y) - 2 * z * w * v) / HZ; y += v / HZ; o[i] = y
    return o
G0 = np.random.default_rng(8)
def acak(s): x = lembut(G0.normal(size=NT), s); return x / np.abs(x).max()
TR = {}
for q, n in (('Y', 'Bu-Yati'), ('A', 'Alin')):
    V, e = lagu(q); TR[q] = dict(V=V, e=e, hentak=pegas(np.clip(lembut(e, .05) - lembut(e, .22), -.5, .6)), keras=lembut(np.clip(e, 0, 1.6), .16), r1=acak(.45), r2=acak(.6), r3=acak(.5), mata1=acak(.10) * .5)
def ambil(q, k, t): i = int(np.clip(t * HZ, 0, NT - 1)); v = TR[q][k]; return v[..., i]
def kedip(t, L_): return max([0.] + [float(np.interp(t - k, [-.07, -.02, .03, .14], [0, 1, 1, 0])) for k in L_])
def mulut(q, t, f=1.):
    v = ambil(q, 'V', t) * f; return dict(atas=v[0], bawah=v[1], rahang=v[2], lebar=v[3], bulat=min(v[4], 1))
# ---------- waktu ----------
kata = lambda b, i, u=1: L[b]['kata'][i][u]; mu = lambda b: L[b]['mulai']; ak = lambda b: L[b]['akhir']
P = dict(a=ak('Y1a') + .10, b=ak('Y1b') + .22, c=ak('A1') + .20, d=ak('Y2') + .30, e=ak('A2') + .28, f=ak('Y3') + .85, g=mu('A3b') - .12); AKHIR = WK['total']
# ---------- akting ----------
def akting_yati(t):
    k = ambil('Y', 'keras', t); h = ambil('Y', 'hentak', t); e = mulut('Y', t, 1.0); e['gx'] = 3.0 + .5 * ambil('Y', 'mata1', t); e['toleh'] = 5.5 + 1.8 * ambil('Y', 'r1', t); e['rx'] = 2.6 * ambil('Y', 'r2', t) + 3 * k; e['ry'] = 5.5 * h + 2.0 * k; e['rot'] = (1.1 * ambil('Y', 'r3', t) + 1.6 * k) * d2r; e['miring'] = -1.2 * k; e['alis'] = -2.0 * h; e['napas'] = 1.6 * np.sin(t * 2.1); e['bx'] = 1.5 * ambil('Y', 'r1', t - .15); e['angguk'] = 2.2 * h; e['merem'] = kedip(t, [P['a'] + 1.0, ak('Y1b') + .02, P['c'] + 1.25, P['c'] + 3.4, P['e'] + .35]); e['bahu'] = 2.5 * k
    s = mu('Y1b'); r = L['Y1b']['kata'][-2][1]
    if t < P['b'] + .4: e['alis'] += jalur([(s, 0), (r - .15, 0), (r + .1, 5), (ak('Y1b'), 3.5)], t); e['besar'] = jalur([(r - .1, 0), (r + .15, .11), (ak('Y1b') + .2, .06)], t); e['rot'] += jalur([(s, -.015), (r - .1, -.01), (r + .25, .045)], t); e['ry'] += jalur([(r - .1, 0), (r + .2, 5)], t); e['sipit'] = jalur([(s, .55), (r - .1, .5), (r + .1, 0)], t)
    elif t < P['d'] + .4:
        s = mu('Y2'); r = L['Y2']['kata'][1][1]; u = L['Y2']['kata'][-3][1]; z = ak('Y2'); e['alis'] += jalur([(s - .2, 1), (s + .05, 6), (r - .1, 3), (r + .2, -.5), (u, 2.5), (z, -1.5)], t); e['besar'] = jalur([(s - .1, 0), (s + .1, .12), (r, 0), (u, .05), (z - .2, .14), (z + .3, .05)], t); e['rot'] += jalur([(s, 0), (s + .25, -.035), (r + .5, .03), (u - .3, -.02), (z - .1, .04)], t); e['rx'] += jalur([(s, 0), (r + .3, -5), (u - .2, 3), (z, 7)], t); e['gy'] = jalur([(r, 0), (r + .35, -1.8), (u - .2, -1.5), (u, 0)], t); e['gx'] += jalur([(r, 0), (r + .35, -3.5), (u - .2, -3), (u, 0)], t); e['ry'] += jalur([(u, 0), (z - .15, 6), (z + .3, 2)], t); e['senyum'] = jalur([(u, 0), (z, -.18), (z + .3, 0)], t)
    else:                                                         # berusaha senyum
        s = P['e']; r = mu('Y3'); z = ak('Y3'); g = jalur([(s, 0), (s + .35, .10), (s + .55, .42), (s + .72, .22), (r - .30, .60), (r - .10, .52), (r + .12, 1.0), (P['f'], 1.03)], t); gt = 1 + .05 * np.sin(t * 57) * ss((t - s - .3) / .3); e['senyum'] = g * gt; gi = jalur([(r - .35, 0), (r, 1)], t); v = .45
        for q in ('atas', 'bawah', 'rahang'): e[q] *= v
        e['lebar'] = e['lebar'] * .3 + .13 * gi; e['atas'] += 2.5 * gi; e['bawah'] += 4.8 * gi; e['rahang'] += 1.6 * gi; e['gigi'] = gi; e['alis'] = jalur([(s, 0), (s + .5, 3), (r, 6), (P['f'], 7)], t) + .5 * np.sin(t * 41) * gi; e['miring'] = jalur([(s, 0), (r, 4.5)], t); e['besar'] = jalur([(r - .2, 0), (r + .3, .15)], t); e['rot'] = jalur([(s, 0), (r, .05), (P['f'], .075)], t); e['toleh'] = jalur([(s, 5), (r, 2)], t); e['gx'] = jalur([(s, 3), (s + .3, 0), (r - .1, 0), (r + .1, 3)], t); e['gy'] = jalur([(s, 0), (s + .25, 1.5), (r - .1, 0)], t); e['sipit'] = .25 * g + .35 * kedip(t, [z + .18, z + .42]); e['rx'] = 2 * ambil('Y', 'r2', t); e['ry'] = -3 * gi + 3 * h
    return e
def akting_alin(t):
    k = ambil('A', 'keras', t); h = ambil('A', 'hentak', t); e = mulut('A', t); e['gx'] = -3.0 + .5 * ambil('A', 'mata1', t); e['toleh'] = -4.0 + 1.5 * ambil('A', 'r1', t); e['rx'] = 2.6 * ambil('A', 'r2', t) - 1.5 * k; e['ry'] = 4.0 * h; e['rot'] = (1.8 * ambil('A', 'r3', t) - .8) * d2r; e['alis'] = 3.0 * h + 1.0 * k; e['angguk'] = 1.8 * h; e['napas'] = 1.2 * np.sin(t * 2.4 + 1); e['bx'] = 1.6 * ambil('A', 'r2', t - .12); e['merem'] = kedip(t, [P['b'] + .12, P['b'] + 2.1, P['c'] - .1, P['f'] + .75, P['f'] + 2.4])
    if t < P['c'] + .4:
        s = mu('A1'); r = L['A1']['kata'][3][1]; u = L['A1']['kata'][5][1]; z = ak('A1'); e['senyum'] = jalur([(s, .35), (r, .30), (u, .5), (z - .2, .75), (z + .2, .85)], t); e['sipit'] = jalur([(s, .15), (u, .2), (z, .75)], t); e['toleh'] += 4.5 * np.sin((t - s) * 15) * ss((t - s + .05) / .1) * ss((s + .75 - t) / .25); e['rx'] += 2.5 * np.sin((t - s) * 15 - .4) * ss((t - s) / .1) * ss((s + .8 - t) / .25); e['gx'] += jalur([(r - .1, 0), (r + .15, 3.2), (u - .15, 3), (u + .05, 0)], t); e['gy'] = jalur([(r - .1, 0), (r + .15, -3.6), (u - .15, -3.2), (u + .05, 0)], t); e['rot'] += jalur([(s, 0), (r + .3, .035), (u, .01), (z, -.06)], t); e['alis'] += jalur([(r, 0), (r + .3, 3), (z, 2)], t)
    else:
        s = P['f']; r = mu('A3a'); c = L['A3a']['kata'][3][1]; z = ak('A3a'); e['besar'] = jalur([(s, .10), (s + .15, .20), (r + .4, .14), (c, .06)], t); e['alis'] += jalur([(s, 3), (s + .15, 6.5), (r + .3, 5), (z, 4)], t); e['miring'] = jalur([(s, 1), (r, 3.2), (z, 3.4)], t); e['senyum'] = jalur([(s, .1), (s + .2, -.45), (r + .2, -.30), (c - .2, .12), (c + .3, .38), (z, .30)], t); e['toleh'] += jalur([(s, 0), (s + .2, 4), (r + .5, 3), (c, -1)], t); e['ry'] += jalur([(s, 0), (s + .18, -6), (r + .3, -4), (c, 0)], t) + 3.2 * np.sin((t - c) * 11) * ss((t - c) / .15) * ss((z - t) / .3); e['gx'] += jalur([(r + .1, 0), (r + .3, 5.5), (c - .3, 5), (c - .1, 0)], t); e['rot'] += jalur([(s, 0), (s + .2, .03), (c, -.02), (z, -.04)], t); e['bahu'] = jalur([(s, 0), (s + .2, 6), (c, 2)], t); o = jalur([(s, 0), (s + .16, 1), (r - .22, .75), (r - .05, 0)], t)   # melongo
        e['bawah'] += 5.5 * o; e['atas'] += 1.6 * o; e['rahang'] += 5 * o; e['lebar'] -= .24 * o; e['bulat'] = max(e['bulat'], o)
    return e
# ---------- gambar dasar ----------
LT = {}
def latar(n):
    if not LT: z = np.load(sys.argv[2]); LT.update({k: z[k] for k in z.files}); LT['buram'] = np.repeat(np.repeat(LT['buram'], 2, 0), 2, 1); LT['buram'] = np.clip(kabur(LT['buram'], 2) + .5, 0, 255).astype(np.uint8)
    return LT[n]
PITA = 48
def potong(A, z, cx, cy):
    """Ambil A dengan pusat (cx, cy) px gambar, z px layar per px gambar (halus, per pita)."""
    xs = np.clip((np.arange(W) + .5 - W / 2) / z + cx - .5, 0, A.shape[1] - 1.01); ys = np.clip((np.arange(H) + .5 - H / 2) / z + cy - .5, 0, A.shape[0] - 1.01); j, i = xs.astype(int), ys.astype(int); fx, fy = (xs - j).astype(np.float32)[None, :, None], (ys - i).astype(np.float32)[:, None, None]; j0 = j[0]; j = j - j0; o = np.empty((H, W, 3), np.float32)
    for r in range(0, H, PITA): k = i[r:r + PITA]; B = A[k[0]:k[-1] + 2, j0:j0 + j[-1] + 2].astype(np.float32); B = B.take(j, 1) * (1 - fx) + B.take(j + 1, 1) * fx; k = k - k[0]; f = fy[r:r + PITA]; o[r:r + PITA] = B[k] * (1 - f) + B[k + 1] * f
    return o
def titik(A, z, cx, cy): return np.clip((np.arange(H) + .5 - H / 2) / z + cy, 0, A.shape[0] - 1).astype(int), np.clip((np.arange(W) + .5 - W / 2) / z + cx, 0, A.shape[1] - 1).astype(int)
def petik(A, i, j): return A[i[0]:i[-1] + 1, j[0]:j[-1] + 1].take(j - j[0], 1).take(i - i[0], 0)
def goyang(t):
    z = ak('Y2') - .28; a = np.exp(-max(t - z, 0) * 5) * (t > z) * 9; return a * np.sin(t * 71), a * np.cos(t * 58)
VIN = None
def pasca(C):
    global VIN
    if VIN is None: y, x = np.mgrid[0:H, 0:W].astype(np.float32); VIN = (1 - .22 * ss((np.hypot((x / W - .5) * 1.0, (y / H - .5) * 1.05) - .36) / .40))[..., None]
    for r in range(0, H, PITA): C[r:r + PITA] *= VIN[r:r + PITA]
    return C
WA = {}
def dekat(q, t, m=1.):
    """Close-up tampak depan."""
    if q not in WA: WA[q] = WJ.Wajah('Bu-Yati' if q == 'Y' else 'Alin')
    if q == 'Y':
        e = akting_yati(t); s = jalur([(P['a'], 3.00), (ak('Y1b') - .5, 3.18), (P['b'] + .3, 3.32)], t) if t < P['b'] + .4 else jalur([(P['c'] - .2, 3.0), (L['Y2']['kata'][-3][1] - .2, 3.35), (ak('Y2') - .1, 3.95), (P['d'] + .3, 4.0)], t) if t < P['d'] + .4 else jalur([(P['e'] - .2, 3.0), (mu('Y3') - .2, 3.7), (P['f'] + .3, 4.35)], t); fx, fy = 208.6, 204; lx, ly = 505, 830; bx, by, bz = 380, 470, 1.7; dx, dy = goyang(t)
    else:
        e = akting_alin(t); s = jalur([(P['b'] - .3, 3.55), (P['c'] + .2, 4.05)], t) if t < P['c'] + .4 else jalur([(P['f'] - .1, 3.7), (P['f'] + .22, 4.35), (mu('A3a') + .5, 4.25), (P['g'] + .2, 4.0)], t); fx, fy = 126.2, 138; lx, ly = 575, 830; bx, by, bz = 945, 470, 1.7; dx = dy = 0
    s = float(s * m); A = latar('buram'); i, j = titik(A, bz / 2 * (1 + (s / 3.4 - 1) * .35), bx * 2, by * 2); X = ((np.arange(W) + .5 - lx - dx) / s + fx).astype(np.float32); Y = ((np.arange(H) + .5 - ly - dy) / s + fy).astype(np.float32); X, Y = np.broadcast_to(X, (H, W)), np.broadcast_to(Y[:, None], (H, W)); O = WA[q].gambar(e, X, Y, True); g = np.array([1.0, .965, .92], np.float32) * (1.03 - .12 * np.linspace(0, 1, H, dtype=np.float32))[:, None, None]; C = np.empty((H, W, 3), np.float32)
    for r in range(0, H, PITA): k = np.s_[r:r + PITA]; o = O[k].astype(np.float32); c = petik(A, i[k], j).astype(np.float32); c *= (255 - o[..., 3:]) * np.float32(1.02 / 255); c += o[..., :3] * g[k]; C[k] = c
    return pasca(C)
# ---------- adegan berdua (tampak samping) ----------
TX, TYN = 1335., 1706.; SY, SA = 1.55, 1.46; XY, XA = TX - 205, TX + 185; VY = J.LAJU * SY / J.PUTAR * 60; VA = SI.LAJU * SA / SI.PUTAR * 60; BERHENTI = ak('Y1a') - .12; HENTI = .30
BULU = [(a, b, c, d, e) for a, b, c, d, e in zip(G0.uniform(-430, 430, 11), G0.uniform(0, 1.5, 11), G0.uniform(230, 330, 11), G0.uniform(0, 6, 11), G0.uniform(.8, 1.35, 11))]
def bulu(C, t, z, cx, cy):
    """Bulu ayam berjatuhan di akhir."""
    t0 = L['A3b']['kata'][1][1] - .3
    for x0, tn, v, f, b in BULU:
        s = t - t0 - tn
        if s < 0: continue
        wx = TX + x0 + 62 * np.sin(s * 2.3 + f); wy = 330 + v * s; X, Y = (wx - cx) * z + W / 2, (wy - cy) * z + H / 2; a = .9 * np.cos(s * 2.3 + f) + .5; l = 52 * b * z; r = int(l * 1.3)
        if wy > TYN - 6 or not (r < X < W - r and r < Y < H - r): continue
        xi, yi = int(X), int(Y); yy, xx = np.mgrid[yi - r:yi + r, xi - r:xi + r].astype(np.float32); u, w = (xx - X) * np.cos(a) + (yy - Y) * np.sin(a), -(xx - X) * np.sin(a) + (yy - Y) * np.cos(a); w = w - .10 * u * u / l; q = np.clip(1 - (u / l) ** 2, 0, 1); lb = .26 * l * q ** .7 * (1 - .3 * u / l) * (1 + .06 * np.sin(u / l * 30)); al = np.clip((lb - np.abs(w)) / (1.6 * z) , 0, 1) * (np.abs(u) < l); bt = np.exp(-(w / (1.6 * z)) ** 2) * (np.abs(u) < l * 1.05); c = np.array([246, 226, 196], np.float32) * (.76 + .20 * ss(.5 - w / np.maximum(lb, 1) * .5))[..., None] - 34 * bt[..., None]; k = C[yi - r:yi + r, xi - r:xi + r]; k += (c - k) * (np.maximum(al * .93, bt * .8 * (al > 0)))[..., None]
def campur(a, b, w): return {k: a[k] * (1 - w) + b[k] * w for k in b}
def pose_yati(t):
    """Berjalan, lalu berhenti dengan satu langkah penutup."""
    if t >= BERHENTI + HENTI: return diam_yati(t)
    p = .29 + (min(t, BERHENTI) - BERHENTI) * 60 / J.PUTAR; sk = J.sikap(p % 1); sk['mulut'] = ambil('Y', 'V', t)[1] * .72; sk['kepala'] += -.02
    if t < BERHENTI: return sk, XY - VY * (BERHENTI - t)
    w = float(ss((t - BERHENTI) / HENTI)); b = diam_yati(t)[0]; b['mulut'] = sk['mulut']; sk = campur(sk, b, w); sk['k2'][1] -= 5 * np.sin(np.pi * w); return sk, XY
def diam_yati(t):
    k = 3.0 * np.sin(t * 2.1); g = jalur([(P['g'], 0), (mu('A3b') + .5, 0), (mu('A3b') + 1.0, -9), (AKHIR - .5, -7)], t); n = ambil('A', 'e', t - .2)
    sk = SI.berdiri_yati(t1=m_(-13 + .5 * k), s1=m_(74 + .8 * k), h1=m_(4), t2=m_(-8), s2=m_(70), naik=.6 + .5 * np.sin(t * 2.1), goyang=1.1 * np.sin(t * 2.1 - .5), kepala=(1.2 * np.sin(t * 1.3) + .9 * n * np.sin(t * 5) + g) * d2r, badan=(1.0 + .4 * np.sin(t * 1.1)) * d2r, sanggul=.5 * np.sin(t * 2.4)); return sk, XY
def pose_alin(t):
    if t >= BERHENTI + HENTI: return diam_alin(t)
    p = .30 + (min(t, BERHENTI) - BERHENTI) * 60 / SI.PUTAR; sk = SI.jalan_alin(p % 1)
    if t < BERHENTI: return sk, XA + VA * (BERHENTI - t)
    w = float(ss((t - BERHENTI) / HENTI)); sk = campur(sk, diam_alin(t)[0], w); sk['k2'][1] -= 6 * np.sin(np.pi * w); return sk, XA
def diam_alin(t):
    h = ambil('A', 'hentak', t); v = ambil('A', 'V', t)[1] * .62
    if t < P['e'] + .4: s = mu('A2'); a = jalur([(s - .3, 0), (s + .2, 1), (ak('A2') - .3, .9), (ak('A2') + .2, .35)], t); q = 7 * np.sin(t * 7.5) * a; sk = dict(t1=m_(24 * a), s1=m_(5 + 62 * a + .8 * q), h1=m_(8 * a - .5 * q), t2=m_(4 + 8 * a), s2=m_(8 + 18 * a), kepala=(jalur([(s, 0), (s + .4, 4), (ak('A2'), -3)], t) + 5 * h) * d2r)
    else: s = mu('A3b'); a = jalur([(s, 0), (s + .4, 1), (ak('A3b') - .2, 1), (ak('A3b') + .4, .15)], t); sk = dict(t1=m_(52 * a), s1=m_(8 + 42 * a + 4 * np.sin(t * 9) * a), h1=m_(6 * a), t2=m_(3), s2=m_(10), kepala=(jalur([(s, 0), (s + .4, -5), (ak('A3b'), 2)], t) + 4 * h) * d2r)
    return SI.berdiri_alin(mulut=v, naik=.6 + .5 * np.sin(t * 2.3 + 1), badan=(-.4 + .5 * np.sin(t * 1.2)) * d2r, rambut=1.0 * np.sin(t * 2.3) + 2 * h, rambutx=.9 * np.sin(t * 1.7), **sk), XA
def tokoh(C, fn, t, S, xr, z, cx, cy, balik, sub):
    """Gambar satu tokoh + buram gerak. xr = titik badan di gambar tokoh."""
    pose, tanah = ((pose_yati, 543) if fn is SI.gambar_yati else (pose_alin, 604)); s = S * z; X0 = (pose(t)[1] - cx) * z + W / 2; Y0 = (TYN - cy) * z + H / 2; w, a = int(172 * s), int((tanah + 6) * s); x0, x1, y0, y1 = max(0, int(X0) - w), min(W, int(X0) + w), max(0, int(Y0) - a), min(H, int(Y0) + int(10 * s))
    if x1 <= x0 + 4 or y1 <= y0 + 4: return
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32); O = 0; kd = kedip(t, [.8, P['d'] + .9, P['g'] + .3, P['g'] + 2.0]) if fn is SI.gambar_yati else kedip(t, [1.2, P['d'] + 1.5, P['g'] + 1.4])
    for i in range(sub): u = t + ((i - (sub - 1) / 2) / sub) * .85 / 60; sk, X = pose(u)[:2]; xx = (gx + .5 - W / 2) / z + cx; xx = (X - xx if balik else xx - X) / S + xr; O = O + fn(sk, xx.astype(np.float32), (((gy + .5 - H / 2) / z + cy - TYN) / S + tanah).astype(np.float32), kd)
    O = O / sub; k = np.array([1.0, .955, .905], np.float32) * (1.02 - .12 * np.linspace(y0 / H, y1 / H, y1 - y0, dtype=np.float32))[:, None, None]; C[y0:y1, x0:x1] = O[..., :3] * k * 255 + C[y0:y1, x0:x1] * (1 - O[..., 3:])
def bayang(xx, yy, t, z, cx, cy, Yg):
    s = 1.; e = lambda x, y, rx, ry, k: k * np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2))
    for pose, S, xr, balik in ((pose_yati, SY, 93, 1), (pose_alin, SA, 90, -1)):
        sk, X = pose(t)[:2]; X = (X - cx) * z + W / 2; q = S * z; s = s * (1 - e(X, Yg - 2 * q, 105 * q, 9 * q, .50)) * (1 - e(X - 30 * q, Yg + 3 * q, 150 * q, 13 * q, .22))
        for k, dx, dy in ((sk['k1'], 0, 0), (sk['k2'], 5, -5)): py = J.PY if balik > 0 else SI.PY; lift = max(0, py - k[1]) + abs(k[2]) * 25; s = s * (1 - e(X + balik * (k[0] + 18 - xr + dx) * q, Yg + (dy * .9 + 1) * q, 46 * q, 5 * q, .78 * np.exp(-lift / 16)))
    return s
def berdua(t, m=1., fokus=None, geser=0.):
    """fokus = titik dunia yang dituju saat zoom transisi."""
    if t < P['a'] + .5: z = jalur([(0, 1.0), (P['a'] + .3, 1.17)], t); cx, cy = TX, jalur([(0, 962), (P['a'] + .3, 1010)], t); n = 'tajam'
    elif t < P['e'] + .5: z = jalur([(P['d'] - .1, 1.80), (P['e'] + .3, 1.56)], t); cx, cy = TX - 8, jalur([(P['d'] - .1, 1240), (P['e'] + .3, 1275)], t); n = 'agak'
    else: z = jalur([(P['g'] - .1, 1.75), (P['g'] + 1.2, 1.42), (AKHIR - .3, 1.0)], t); cx, cy = TX - 5, jalur([(P['g'] - .1, 1290), (P['g'] + 1.2, 1200), (AKHIR - .3, 965)], t); n = 'tajam'
    if fokus is not None: cx += (fokus[0] - cx) * geser; cy += (fokus[1] - cy) * geser
    z *= m; z = max(z, .97); A = latar(n); cx = np.clip(cx, W / 2 / z, A.shape[1] - W / 2 / z); cy = np.clip(cy, H / 2 / z, A.shape[0] - H / 2 / z); C = potong(A, z, cx, cy); jl = t < BERHENTI + HENTI; Yg = (TYN - cy) * z + H / 2; ya = int(np.clip(Yg - 60 * z, 0, H))
    if ya < H:
        y4, x4 = np.mgrid[ya:H, 0:W].astype(np.float32)
        def bay(xx, yy): return [bayang(xx, yy, t, z, cx, cy, Yg)]
        s = J.halus(bay, x4, y4, 5)[0]; C[ya:] *= 1 - (1 - s[..., None]) * np.array([.92, .95, 1.], np.float32)
    tokoh(C, SI.gambar_yati, t, SY, 93, z, cx, cy, False, 3 if jl else 1); tokoh(C, SI.gambar_alin, t, SA, 90, z, cx, cy, True, 3 if jl else 1)
    if t > P['g']: bulu(C, t, z, cx, cy)
    return pasca(C)
# ---------- transisi ----------
def geser(A, B, p, v):
    """Kamera menoleh cepat ke kanan (v > 0) atau kiri, dengan buram gerak."""
    L_, R_ = (A, B) if v > 0 else (B, A); o = int(round((p if v > 0 else 1 - p) * W)); b = max(1, int(abs(v))); G = np.empty((H, W, 3), np.float32)
    for r in range(0, H, PITA): k = np.s_[r:r + PITA]; K = np.concatenate([L_[k], R_[k]], 1); c = np.cumsum(np.pad(K, ((0, 0), (b + 1, b), (0, 0)), 'edge').astype(np.float64), 1); G[k] = (c[:, 2 * b + 1 + o:][:, :W] - c[:, o:][:, :W]) / (2 * b + 1)
    return G
def zoomburam(C, k, n=12, fx=W / 2, fy=H * .45):
    if k <= .004: return C
    T = [titik(C, z, fx + (W / 2 - fx) / z, fy + (H / 2 - fy) / z) for z in (1 + k * i / (n - 1) for i in range(n))]; G = np.zeros((H, W, 3), np.float32)
    for r in range(0, H, PITA):
        for i, j in T: G[r:r + PITA] += petik(C, i[r:r + PITA], j)
        G[r:r + PITA] /= n
    return G
KEP_Y, KEP_A = (XY + 30, TYN - 440 * SY), (XA - 25, TYN - 520 * SA)
def adegan(i, t, m=1., g=0.):
    if i == 0: return berdua(t, m, KEP_Y if t < P['a'] + .5 else None, g)
    if i == 4: return berdua(t, m, KEP_Y, g)
    if i == 7: return berdua(t, m)
    return dekat('Y' if i in (1, 3, 5) else 'A', t, m)
BATAS = [P['a'], P['b'], P['c'], P['d'], P['e'], P['f'], P['g']]; GAYA = ['masuk', 'kanan', 'kiri', 'keluar', 'masuk', 'kanan', 'keluar']; LAMA = dict(masuk=.36, keluar=.40, kanan=.26, kiri=.26)
def bingkai(t):
    for i, (b, g) in enumerate(zip(BATAS, GAYA)):
        d = LAMA[g]; p = (t - b) / d + .5
        if 0 < p < 1:
            if g in ('kanan', 'kiri'): q = float(ss(p)); v = 6 * p * (1 - p) / d / 60 * W * .5; return geser(adegan(i, t), adegan(i + 1, t), q, v if g == 'kanan' else -v)
            x = float(ss((p - .32) / .36)); C = 0.
            if g == 'masuk': ma, mb = 1 + .95 * p ** 2.4, 1 - .20 * (1 - p) ** 2; gs = float(ss(p * 1.25)); k = .16 * np.exp(-((p - .5) / .22) ** 2)
            else: ma, mb = 1 - .16 * p ** 2, 1 + .55 * (1 - p) ** 2.2; gs = 0.; k = .15 * np.exp(-((p - .5) / .22) ** 2)
            if x < 1: C = C + adegan(i, t, ma, gs) * (1 - x)
            if x > 0: C = C + adegan(i + 1, t, mb) * x
            return zoomburam(C, k)
    return adegan(sum(t >= b for b in BATAS), t)
def selesai(C, t):
    o = np.empty(C.shape, np.uint8)
    for r in range(0, H, PITA): o[r:r + PITA] = np.clip(C[r:r + PITA] + .5, 0, 255)
    return o
def kerja(a):
    f, tmp = a; C = selesai(bingkai(f / FPS), f / FPS); C.tofile(f'{tmp}/{f}.raw'); return f
def contoh(t): return selesai(bingkai(t), t)
if __name__ == '__main__':
    ke = sys.argv[3]
    if len(sys.argv) > 4:
        T = [float(v) for v in sys.argv[4].split(',')]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 4
        with ProcessPoolExecutor(4) as ex: R = [r[1::3, 1::3] for r in ex.map(contoh, T)]
        R += [np.zeros_like(R[0])] * (-len(R) % n); tulis(np.concatenate([np.concatenate(R[i:i + n], 1) for i in range(0, len(R), n)], 0).astype(np.float32), ke); print({k: round(v, 2) for k, v in P.items()}, round(AKHIR, 2)); sys.exit()
    N = int(round((float(os.environ['SAMPAI']) if 'SAMPAI' in os.environ else AKHIR) * FPS)); tmp = tempfile.mkdtemp(); M0 = int(round(float(os.environ.get('MULAI', 0)) * FPS)); p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-ss',str(M0 / FPS),'-i',WK['suara'],'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','17','-preset','faster','-c:a','aac','-b:a','192k','-ar','48000','-af','apad','-t',f'{(N - M0) / FPS:.3f}','-movflags','+faststart',ke], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex:
        for f in ex.map(kerja, [(f, tmp) for f in range(M0, N)], chunksize=3):
            q = f'{tmp}/{f}.raw'
            with open(q, 'rb') as h: p.stdin.write(h.read())
            os.remove(q)
    p.stdin.close(); print('selesai', p.wait(), N - M0, 'bingkai'); os.rmdir(tmp)
