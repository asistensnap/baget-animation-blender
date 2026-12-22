"""Tambahan tampak samping: mulut bicara, pose berdiri, dan Alin (kaki berlutut, celana).
   python sisi.py cek.png"""
import sys, json, numpy as np
import jalan as Y
from cepat import Tekstur
from dasar2d import ss, tulis
from jalan import ambil, putar, halus, G, cosp, d2r
AK = 'D:/Baget Animation Blender/01-Karakter/'
JA = json.load(open(AK + 'Alin/3-rig/2d/rangka.json')); BA = {}
MULUT = {'Bu-Yati': dict(sudut=(140.5, 132.0), depan=(151.4, 126.2), hidung=119.5, dagu=149, k=1.25), 'Alin': dict(sudut=(131.0, 107.9), depan=(142.2, 108.2), hidung=103.2, dagu=127.5, k=1.0)}
def bagian_alin():
    if not BA:
        for n, v in np.load(AK + 'Alin/3-rig/2d/bagian.npz').items(): BA[n] = Tekstur(v, 2, .5)
    return BA
def mulut_sisi(T, qx, qy, b, M):
    """Ambil gambar kepala samping dengan mulut terbuka sebesar b (px di ujung bibir)."""
    (xs, ys), (xd, yd) = M['sudut'], M['depan']; k = M['k']; t = np.clip((qx - xs) / (xd - xs), 0, 1.15); yl = ys + (yd - ys) * t; o = b * t ** .75; yU, yL = yl - .28 * o, yl + .72 * o; w = ss((qx - xs + 24 * k) / (24 * k)) * .55 * b
    a = qy + .28 * o * ss((qy - M['hidung']) / np.maximum(yU - 2.2 - M['hidung'], .8)); r = ss((qy - yL) / (M['dagu'] - yd)); c = qy - (.72 * o * (1 - r) + w * r) * (1 - ss((qy - M['dagu'] - w) / 16)); dalam = (qy > yU) & (qy < yL) & (t > 0); v = np.where(qy < (yU + yL) / 2, np.minimum(a, yl), np.maximum(c, yl)); L = ambil(T, qx, v)
    m = np.clip((qy - yU) / .4, 0, 1) * np.clip((yL - qy) / .4, 0, 1) * (t > 0) * np.clip((xd - 1.0 - .10 * o - qx) / .6 + .5, 0, 1); L = np.where((dalam & (qx > xd - 1.5 - .1 * o))[..., None], 0, L); C = np.empty(qx.shape + (4,), np.float32); C[:] = (.24, .06, .07, 1)
    g = ss((yl + 1.2 * k - qy) / .4) * ss((t - .25) / .15); C[..., :3] += (np.array([.93, .89, .82], np.float32) - C[..., :3]) * g[..., None]; ld = ss((qy - (yL - .32 * o)) / .8) * (t < .85); C[..., :3] += (np.array([.72, .30, .29], np.float32) - C[..., :3]) * (ld * (1 - g))[..., None]; return L * (1 - m[..., None]) + C * m[..., None]
# ---------- Alin ----------
PUTAR, TAPAK, AA = 50, .60, 47.; LAJU = 2 * AA / TAPAK; PX, PY = JA['pergelangan']; HX, HY = JA['tumit']; UX, UY = JA['ujung']; QX, QY = JA['pinggul']; LX, LY = JA['lutut']; P1, P2 = np.hypot(LX - QX, LY - QY), np.hypot(PX - LX, PY - LY); A1, A2 = np.arctan2(LY - QY, LX - QX), np.arctan2(PY - LY, PX - LX)
def tapak(p):
    if p < .12: a = -17 * (1 - ss(p / .12)) * d2r; x, y = putar(PX, PY, HX, HY, a)
    elif p < .34: a = 0.; x, y = PX, PY
    else: a = 36 * ss((p - .34) / (TAPAK - .34) * .82) / ss(.82) * d2r; x, y = putar(PX, PY, UX - 14, UY, a)
    return np.array([x + AA - LAJU * p, y, a])
def kaki(p):
    p = p % 1
    if p <= TAPAK: return tapak(p)
    e = 1e-3; R0, R1 = tapak(TAPAK), tapak(0.); V0, V1 = (R0 - tapak(TAPAK - e)) / e, (tapak(e) - R1) / e; L = 1 - TAPAK; t = (p - TAPAK) / L; V1 = np.array([V1[0], V1[1] * .3, 0]); V0 = np.array([V0[0], V0[1] * .8, V0[2] * .6])
    q = (2 * t**3 - 3 * t**2 + 1) * R0 + (t**3 - 2 * t**2 + t) * L * V0 + (-2 * t**3 + 3 * t**2) * R1 + (t**3 - t**2) * L * V1; q[1] -= 16 * np.sin(np.pi * t) ** 2; return q
def lutut(k, hx, hy):
    """Dari pinggul ke pergelangan: sudut paha, lutut, telapak (lutut menekuk ke depan)."""
    dx, dy = k[0] - hx, k[1] - hy; d = min(np.hypot(dx, dy), P1 + P2 - .15); a = np.arctan2(dy, dx); c = np.arccos(np.clip((P1 * P1 + d * d - P2 * P2) / (2 * P1 * d), -1, 1)); t1 = a - c; kx, ky = hx + P1 * np.cos(t1), hy + P1 * np.sin(t1); t2 = np.arctan2(k[1] - ky, k[0] - kx); return t1 - A1, t2 - A2 - (t1 - A1), k[2] - (t2 - A2)
def jalan_alin(p):
    k1, k2 = kaki(p), kaki(p + .5); dua = lambda d: cosp(2 * (p - d)); m = lambda a: -a * d2r; sinp = lambda q: np.sin(2 * np.pi * q)
    return dict(k1=k1, k2=k2, naik=7.0 + 3.6 * dua(.07), badan=(2.2 + 1.0 * dua(.055)) * d2r, kepala=(-1.5 - 2.0 * dua(.14)) * d2r, kx=1.0 * dua(.17), ky=1.2 * dua(.15), t1=m(-2 - 25 * cosp(p - .03)), s1=m(12 + 17 * (1 - cosp(p - .12)) / 2), h1=m(-8 * sinp(p - .08)), t2=m(2 + 23 * cosp(p - .03)), s2=m(12 + 18 * (1 + cosp(p - .12)) / 2), h2=m(8 * sinp(p - .08)), bx=-3.0 * cosp(p - .03), rambut=5.0 * dua(.24), rambutx=2.6 * dua(.30), mulut=0.)
def berdiri_alin(**q): return {**dict(k1=np.array([PX, PY, 0.]), k2=np.array([PX + 9., PY, 0.]), naik=.6, badan=0., kepala=0., kx=0., ky=0., t1=0., s1=-.08, h1=0., t2=-.05, s2=-.12, h2=0., bx=0., rambut=0., rambutx=0., mulut=0.), **q}
def berdiri_yati(**q): return {**dict(k1=np.array([Y.PX, Y.PY, 0.]), k2=np.array([Y.PX + 7., Y.PY, 0.]), o1=0., o2=7., naik=.6, badan=0., kepala=0., kx=0., ky=0., t1=0., s1=-.12, h1=0., t2=-.05, s2=-.15, h2=0., bx=0., depan=.42, belakang=.42, d1=0., goyang=0., sanggul=0., rok=0., p=.12, mulut=0.), **q}
def gambar_alin(sk, x, y, kedip=0.):
    B = bagian_alin(); by = sk['naik']; bhx, bhy = JA['bahu']; sx, sy = JA['siku']; wx, wy = JA['pergelangan_tangan']; nx, ny = JA['leher']; O = np.zeros(x.shape + (4,), np.float32)
    def sub(cek, f):
        yy, xx = np.nonzero(cek)
        if len(yy) == 0: return
        s = np.s_[yy.min():yy.max() + 1, xx.min():xx.max() + 1]; L = f(x[s], y[s]); O[s] = L + O[s] * (1 - L[..., 3:])
    sbx, sby = putar(bhx, bhy, QX, QY, sk['badan'])
    def tangan(tx, ty, a, e, h, gel):
        def peta(X_, Y_):
            qx, qy = X_ - tx, Y_ - ty
            for _ in range(6):
                w1 = ss((qy - 152) / 40); w2 = ss((qy - 230) / 38); u, v = putar(X_ - tx, Y_ - ty, bhx, bhy, -a * w1); u, v = putar(u, v, sx, sy, -e * w2); qx, qy = putar(u, v, wx, wy, -h * ss((qy - 316) / 26))
            return qx, qy, Y.jarak_lengan(X_ - tx, Y_ - ty, ((bhx, bhy), (sx, sy), (wx, wy), (wx + 6, wy + 48)), a, e, h, 50)
        def f(X_, Y_): qx, qy, m = halus(peta, X_, Y_); L = ambil(B['tangan'], qx, qy); L *= m[..., None]; return L * np.array([*gel, 1], np.float32)
        return f
    def tungkai(k, gel, dx, dy):
        hx, hy = QX + dx, QY + by * .9 + dy; a, e, h = lutut((k[0] + dx, k[1] + dy, k[2]), hx, hy)
        def peta(X_, Y_):
            qx, qy = X_ - dx, Y_ - dy - by * .9
            for _ in range(7):
                w1 = ss((qy - 292) / 40); w2 = ss((qy + .15 * (qx - LX) - 418) / 40); u, v = putar(X_ - dx, Y_ - dy - by * .9, QX, QY, -a * w1); u, v = putar(u, v, LX, LY, -e * w2); qx, qy = putar(u, v, PX, PY, -h * ss((qy - 552) / 16))
            return qx, qy
        return lambda X_, Y_: ambil(B['kaki'], *halus(peta, X_, Y_)) * np.array([*gel, 1], np.float32)
    jauh = (.80, .76, .75)
    sub((y > 120) & (y < 430), tangan(sbx - bhx + 8 - sk['bx'], sby - bhy + by - 1, sk['t2'], sk['s2'], sk['h2'], jauh)); kk = (y > 270) & (x > 0) & (x < 205); sub(kk, tungkai(sk['k2'], (.72, .72, .75), 5, -5)); sub(kk, tungkai(sk['k1'], (1, 1, 1), 0, 0))
    def peta(X_, Y_):
        qx, qy = X_, Y_ - by
        for _ in range(4):
            wb = ss((345 - qy) / 80); wk = ss((152 - qy) / 26) + (1 - ss((152 - qy) / 26)) * ss((58 - qx) / 14) * ss((236 - qy) / 70) * .7; ux, uy = putar(qx, qy, QX, QY, sk['badan']); ux, uy = (ux - qx) * wb, (uy - qy) * wb; hx, hy = putar(qx, qy, nx, ny, sk['kepala']); ux += (hx - qx + sk['kx']) * wk; uy += (hy - qy + sk['ky']) * wk
            g = ss((60 - qx) / 26) * ss((qy - 70) / 110) + .5 * G(qx, qy, 118, 165, 20); uy += sk['rambut'] * .45 * g; ux += (sk['rambutx'] - 1.4) * g; qx, qy = X_ - ux, Y_ - by - uy
        ax = 80 + 26 * np.sin(-sk['t1'] + .1) * np.clip((qy - 172) / 80, 0, 2); t = 1 - .16 * np.exp(-((qx - ax - 15) / 20) ** 2) * ss((qy - 175) / 40); return qx, qy, t
    def tubuh(X_, Y_):
        qx, qy, t = halus(peta, X_, Y_); L = mulut_sisi(B['badan'], qx, qy, sk['mulut'], MULUT['Alin']) if sk.get('mulut', 0) > .05 else ambil(B['badan'], qx, qy); L[..., :3] *= t[..., None]
        if kedip > 0: ex, ey = JA['mata']; r = ((qx - ex) / 7.6) ** 2 + ((qy - ey) / 7.6) ** 2; m = np.clip((1.1 - r) * 3, 0, 1) * np.clip((ey - 7.5 + 14 * kedip - qy) / 1.0, 0, 1) * L[..., 3]; c = np.array([.86, .58, .47], np.float32) * (1 - .55 * np.exp(-((qy - (ey - 7 + 13 * kedip)) / 1.1) ** 2) * (r < 1.1))[..., None]; L[..., :3] = L[..., :3] * (1 - m[..., None]) + c * m[..., None]
        return L
    sub((y < 330) & (x > -30) & (x < 225), tubuh); sub((y > 130) & (y < 430), tangan(sbx - bhx + sk['bx'], sby - bhy + by, sk['t1'], sk['s1'], sk['h1'], (1, 1, 1))); return O
gambar_yati = Y.gambar
if __name__ == '__main__':
    r = []; m = lambda a: -a * d2r; S = 1.0; H, W = 640, 300; Yy, Xx = np.mgrid[0:H, 0:W].astype(np.float32); x, y = (Xx - 60) / S, (Yy - 20) / S
    for i in range(6): r.append(gambar_alin(jalan_alin(i / 6), x, y))
    r += [gambar_alin(berdiri_alin(t1=m(22), s1=m(75), h1=m(10), mulut=5., kepala=.05), x, y), gambar_alin(berdiri_alin(), x, y, 1.), gambar_yati(berdiri_yati(mulut=8., t1=m(48), s1=m(62)), x, y), gambar_yati(berdiri_yati(t1=m(-14), s1=m(75), t2=m(-10), s2=m(70)), x, y)]
    o = np.concatenate([v[..., :3] * 255 + np.array([100, 125, 115]) * (1 - v[..., 3:]) for v in r], 1); w = W * 5; tulis(np.concatenate([o[:, :w], o[:, w:]], 0), sys.argv[1])
    b = max(kaki(p)[1] + 0 for p in np.arange(0, TAPAK, .02)); print('pergelangan terendah', round(b, 2), 'dari', PY)
