"""Wajah tampak depan yang bisa bicara dan berekspresi (untuk close-up). Satuan: piksel kepala besar di lembar karakter.
   python wajah.py cek.png   -> lembar contoh ekspresi"""
import sys, numpy as np
from dasar2d import ss, tulis
from jalan import putar, halus
from cepat import Tekstur
AK = 'D:/Baget Animation Blender/01-Karakter/'; K, TEPI = 3, 40
D = {
 'Alin': dict(k=1.0, mx=126.2, hw=24.5, bibir=[(101.7,161.1),(106.7,164.8),(112.2,166.3),(120,168.1),(126.1,168.8),(133.3,168.1),(140,166.3),(145.6,164.4),(150.6,160.3)], tebal=4.8, hidung=157, dagu=194, muka=(126,132,60,66), pipi=[(88,142),(164,142)],
  leher=(126,232), kepala=(196,292), alis=[(94,95,17,5.5),(152,95,14,5.5)], kelopak='tarik', atap=101,
  mata=[dict(a=[(79.8,122),(82.2,116.7),(86.7,113.3),(93.3,110.6),(100,111.7),(105.6,116.7),(107.8,123.3),(109.4,130.6)], b=[(79.8,122.2),(81.1,126.7),(85.6,131.1),(92.2,133.3),(98.9,133.1),(104.4,131.7),(109.4,130.8)], c=(96.9,121.1,10)),
        dict(a=[(141.7,130.2),(143.3,121),(146.7,114.4),(152.2,110.9),(157.8,110.2),(164.4,112.8),(169.4,116.7),(171.7,121.1)], b=[(141.7,130.6),(146.7,132),(154.4,133.5),(162.2,132.2),(168.9,127.8),(171.7,121.6)], c=(153.3,121.7,10))], senyum=(9, 6, 11), datar=-.30),
 'Bu-Yati': dict(k=1.3, mx=208.6, hw=30.8, bibir=[(177.8,241.7),(183.3,237.2),(189.4,234.1),(195.6,232.8),(202.2,232.8),(207.8,233.1),(214.4,232.6),(221.1,232.8),(227.8,234.4),(233.9,238),(239.4,244.4)], tebal=4.5, hidung=218, dagu=272, muka=(208,200,84,84), pipi=[(152,212),(264,212)],
  leher=(208,300), kepala=(262,330), alis=[(173,167,21,6),(241,167,21,6)], kelopak='tutup', atap=160,
  mata=[dict(a=[(156.1,178.7),(160,173.9),(164.4,172),(170,172),(176.7,173.3),(182.2,176.7),(186.7,181.1),(188.9,184.2)], b=[(156.1,179),(160,182.8),(165.6,186.1),(173.3,187.2),(180,186.7),(185.6,185),(188.9,184.4)], c=(174.4,179.2,7.6)),
        dict(a=[(225,184.2),(228.9,179.4),(233.3,175.6),(238.9,173.1),(245.6,171.7),(251.1,172),(255.6,175),(257.8,178.2)], b=[(225,184.4),(230,185.6),(236.7,187),(243.3,187.2),(250,185),(255,181.7),(257.8,178.4)], c=(239.7,179.2,7.6))], senyum=(17, 7, 15), datar=.42)}
NOL = dict(rx=0., ry=0., rot=0., toleh=0., angguk=0., bx=0., napas=0., bahu=0., atas=0., bawah=0., rahang=0., lebar=0., senyum=0., gigi=0., alis=0., miring=0., merem=0., besar=0., sipit=0., gx=0., gy=0., bulat=0.)
GA = lambda x, y, cx, cy, rx, ry: np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2) / 2)
def licin(P, dx=.25, s=1.2):
    """Garis halus lewat titik-titik: tabel rapat untuk np.interp."""
    P = np.array(P, float); x = np.arange(P[0, 0], P[-1, 0] + dx, dx); y = np.interp(x, P[:, 0], P[:, 1]); r = int(3 * s / dx); k = np.exp(-(np.arange(-r, r + 1) * dx) ** 2 / 2 / s / s); k /= k.sum(); m = np.r_[2 * y[0] - y[r:0:-1], y, 2 * y[-1] - y[-2:-r - 2:-1]]; return x, np.convolve(m, k, 'valid')
class Wajah:
    def __init__(s, nama):
        s.d = D[nama]; s.T = Tekstur(np.load(AK + nama + '/3-rig/2d/depan.npz')['depan'], K, TEPI * K - .5, 3); s.T.gy = -.5; s.bibir = licin(s.d['bibir']); s.mata = [dict(a=licin(m['a'], s=.8), b=licin(m['b'], s=.8), c=m['c'], x0=m['a'][0][0], x1=m['a'][-1][0]) for m in s.d['mata']]
    def ambil(s, u, v): return s.T.ambil(u, v)
    def lengkung(s, e, X, Y):
        d = s.d; mx = d['mx']; px, py = d['leher']; y1, y2 = d['kepala']; cx, cy, Rx, Ry = d['muka']; k = d['k']; sx, sy, sg = d['senyum']; q = X, Y; yb = np.interp(mx, *s.bibir); sud = e['senyum'] + d['datar'] * min(1., max(e['atas'] + e['bawah'], 0) / 12) * (1 - .6 * abs(np.clip(e['senyum'], -1, 1)))
        for _ in range(6):
            x, y = q; w = ss((y2 - y) / (y2 - y1)); hx, hy = putar(x, y, px, py, e['rot']); ux = (hx - x + e['rx']) * w + e['bx'] * (1 - .4 * w) * np.clip((560 - y) / 260, 0, 1); uy = (hy - y + e['ry']) * w + (e['napas'] * GA(x, y, mx, y2 + 70, 90, 60) - e['bahu'] * ss((y - y1) / 60) * ss((y2 + 160 - y) / 120))
            f = np.clip(1 - ((x - cx) / Rx) ** 2 * .8 - ((y - cy) / Ry) ** 2 * .8, 0, 1); f = f * (2 - f); ux += e['toleh'] * f; uy += e['angguk'] * f
            for i, (ax, ay, rx, ry) in enumerate(d['alis']): sisi = 1 if i else -1; uy += (-e['alis'] - e['miring'] * np.clip((x - ax) * -sisi / rx, -1.2, 1.2)) * GA(x, y, ax, ay, rx, ry * 1.25)
            for sisi in (-1, 1): uy += -sud * sx * GA(x, y, mx + sisi * d['hw'] * 1.02, np.interp(mx + sisi * d['hw'], *s.bibir), sg * 1.0, sg * 1.05); ux += e['senyum'] * sy * .55 * sisi * GA(x, y, mx + sisi * d['hw'], yb + 3, sg, sg)
            uy += sud * sx * .16 * GA(x, y, mx, yb + 2, d['hw'] * .5, 9) + (y - yb) * .20 * e['bulat'] * GA(x, y, mx, yb, d['hw'] * .8, 9 * k)
            for ax, ay in d['pipi']: uy += -max(e['senyum'], 0) * 3.0 * k * GA(x, y, ax, ay, 16 * k, 12 * k)
            ux += (x - mx) * e['lebar'] * GA(x, y, mx, yb, d['hw'] * 1.15, 17 * k)
            for m in d['mata']: a, b, r = m['c']; uy += (y - b) * e['besar'] * GA(x, y, a, b, r * 1.8, r * 1.35)
            q = X - ux, Y - uy
        return q
    def mulut(s, e, u, v):
        """Buka bibir di garis bibir; keluar titik sumber, warna dalam mulut, dan topengnya.
        Sudut bibir tetap rapat, bukaan membulat; gigi menempel di tengkorak (tidak ikut bibir) dan meredup ke samping."""
        d = s.d; k = d['k']; hw = d['hw']; t = (u - d['mx']) / hw; yl = np.interp(u, *s.bibir).astype(np.float32); yc = float(np.interp(d['mx'], *s.bibir)); bl = float(np.clip(e['bulat'], 0, 1)); bk = e['atas'] + e['bawah']; gg = float(np.clip(e['gigi'], 0, 1))
        lb = (.90 - .20 * bl + .06 * gg) * (.74 + .26 * min(1., bk / 7)); r = np.clip(1 - (t / lb) ** 2, 0, 1); up, dn = e['atas'] * k * r ** (.95 - .35 * bl), e['bawah'] * k * r ** (.72 - .20 * bl); yU, yL = yl - up, yl + dn; yn, yd = d['hidung'], d['dagu']; ch = e['rahang'] * k
        wj = np.exp(-(t / 1.7) ** 2 / 1.4); a = v + up * ss((v - yn) / np.maximum(yU - d['tebal'] - yn, 1.5)); r = np.clip((v - yL) / np.maximum(yd + ch - yL, 1), 0, 1); g = r * r * (3 - 2 * r); b = v - (dn * (1 - g) + ch * wj * g) * (1 - ss((v - yd - ch) / (26 * k)))
        atas = v < (yU + yL) / 2; w = np.where(atas, np.minimum(a, yl), np.maximum(b, yl)); buka = np.clip((v - yU) / .8 + .1, 0, 1) * np.clip((yL - v) / .8 + .1, 0, 1) * ss((yL - yU) / (1.8 * k)) * (np.abs(t) < lb)
        W0 = np.where((v > yn) & (v < yd + ch + 27 * k), w, v); a_, b_ = np.nonzero(buka > 0)
        if len(a_) == 0: return W0, None, None, None
        kt = np.s_[a_.min():a_.max() + 1, b_.min():b_.max() + 1]; u, v, t, yl, yU, yL = (q[kt] for q in (u, v, t, yl, yU, yL)); q = np.abs(t) / lb
        # rongga: merah tua, lebih terang ke bawah
        h = np.maximum(yL - yU, .1); z = np.clip((v - yU) / h, 0, 1); C = np.array([66, 18, 20], np.float32) + np.array([44, 18, 16], np.float32) * (z * z)[..., None]
        # lidah: gundukan lembut di dasar mulut
        tb = np.clip(e['bawah'] * k * .60 - 1.2 * k, 0, 8 * k)
        if tb > .4: rho = np.sqrt((t / (.70 * lb)) ** 2 + ((v - yL - .8 * k) / (tb + .8 * k)) ** 2); m = ss((1.04 - rho) / .30); li = .80 + .26 * np.exp(-(((t + .10) / .30) ** 2 + ((v - yL + tb * .50) / (tb * .45 + .3)) ** 2)); C += (np.array([192, 88, 82], np.float32) * li[..., None] - C) * (m * .92)[..., None]
        # gigi atas
        cf = np.where(yl < yc, .82, .22 + .74 * float(np.clip(e['senyum'], 0, 1))); T = (2.5 * (1 - .75 * bl) + 3.3 * gg) * k; c = np.arcsin(np.clip(t * .86, -1, 1)) * hw / (6.0 * k); f = np.abs(c - np.round(c)); yt = yc + (yl - yc) * cf + T - .7 * k * t * t - .45 * k * np.exp(-(f / .10) ** 2)
        m = ss((yt - v) / (.9 * k) + .5) * ss((1.0 - q) / .30) * ss(h / (2.2 * k)); te = (1 - .48 * ss(q) ** 1.3) * (.66 + .34 * ss((v - yU) / (2.6 * k))) * (1 - .10 * np.exp(-(f / .055) ** 2) * (1 - q)) * (1 - .06 * ss((v - yt + 2 * k) / (2 * k))); C += (np.array([240, 229, 211], np.float32) * te[..., None] - C) * m[..., None]
        # bayangan bibir ke dalam mulut
        C *= (.62 + .38 * ss((v - yU) / (1.6 * k)) * ss((yL - v) / (1.0 * k) + .25))[..., None]
        return W0, C, buka[kt], kt
    def kelopak(s, e, m, u, v):
        d = s.d; yT = np.interp(u, *m['a']); yB = np.interp(u, *m['b']); dl = (u > m['x0']) & (u < m['x1']); tg = np.where(dl, yB - yT, 0); c = e['merem']; naik = e['sipit'] * .30 * tg; geser = np.clip(c * (tg - .2), 0, None); tepi = yT + geser; gel = np.ones_like(u); w = v; x = u
        bw = yB - naik; w = np.where(v > bw, v + naik * (1 - ss((v - bw) / (13 * d['k']))), w)                              # kelopak bawah naik (menyipit)
        cx, cy, r = m['c']; dalam = dl & (w > yT) & (w < yB); rho = np.sqrt(((w - cy) / (r * 1.25)) ** 2 + ((u - cx - e['gx'] * .5) / (r * 1.7)) ** 2); g = ss((1 - rho) / .42) * ss((w - yT + 1.5) / 3) * ss((yB - w + 1.5) / 3); x = np.where(dalam, u - e['gx'] * g, x); w2 = np.where(dalam, np.clip(w - e['gy'] * g, yT + .2, yB - .2), w)
        if c > .01:
            if d['kelopak'] == 'tarik': lash = 3.4; p = np.clip((v - d['atap']) / np.maximum(tepi - lash - d['atap'], 1), 0, 1); w2 = np.where((v < tepi) & (v > d['atap']), v - geser * p, w2)
            else: ku = (v > yT - .3) & (v < tepi) & dl; w2 = np.where(ku, 2 * yB + 2.2 - 0 * v + (tepi - v) * .8 - yB, w2); x = np.where(ku, u, x); gel = np.where(dl, 1 - .62 * np.exp(-((v - tepi) / .8) ** 2) * ss(geser / 1.5) - .10 * ku * np.clip((tepi - v) / 8, 0, 1), 1)
        return x, w2, gel
    def gambar(s, e, X, Y, bulat8=False):
        """X, Y = kisi titik layar dalam satuan wajah (Y,X teratur). Keluar RGBA premultiplied 0..1."""
        e = {q: float(w) for q, w in {**NOL, **e}.items()}; u, v = halus(lambda a, b: s.lengkung(e, a, b), X, Y, 10); d = s.d; k = d['k']; P = M = None
        def kotak(x0, x1, y0, y1):
            c = (u[::6, ::6] > x0) & (u[::6, ::6] < x1) & (v[::6, ::6] > y0) & (v[::6, ::6] < y1); a, b = np.nonzero(c)
            return np.s_[max(a.min() * 6 - 6, 0):a.max() * 6 + 7, max(b.min() * 6 - 6, 0):b.max() * 6 + 7] if len(a) else None
        lap = []
        q = kotak(d['mx'] - 80 * k, d['mx'] + 80 * k, d['hidung'] - 2, d['dagu'] + (e['rahang'] + 28) * k)
        if q is not None and max(e['atas'], e['bawah'], e['rahang']) > .02: w, C, M, kt = s.mulut(e, u[q], v[q]); v[q] = w; lap += [(q, kt, C / 255, M[..., None])] if C is not None else []
        gl = []
        for m in s.mata:
            r = kotak(m['x0'] - 5, m['x1'] + 5, d['atap'] - 1, m['c'][1] + m['c'][2] + 16 * k)
            if r is not None: x, w, g = s.kelopak(e, m, u[r], v[r]); u[r], v[r] = x, w; gl.append((r, g[..., None]))
        if bulat8:
            O = s.T.ambil8(u, v)
            for r, g in gl: O[r][..., :3] = O[r][..., :3] * g + .5
            for r, kt, C, M in lap: z = O[r][kt]; f = z[..., :3].astype(np.float32); z[..., :3] = np.clip(f + (C * z[..., 3:] - f) * M + .5, 0, 255)
            return O
        O = s.ambil(u, v)
        for r, g in gl: O[r][..., :3] *= g
        for r, kt, C, M in lap: z = O[r][kt]; z[..., :3] += (C * z[..., 3:] - z[..., :3]) * M
        return O
# bentuk mulut per bunyi: atas, bawah, rahang, lebar, bulat
BUNYI = dict(tutup=(0, 0, 0, 0, 0), a=(1.8, 10.5, 8, -.05, .10), e=(1.2, 5.2, 3.6, -.02, .10), é=(1.7, 6.2, 4.2, .05, 0), i=(1.6, 3.6, 2.0, .10, 0), o=(1.6, 8.0, 6.4, -.26, .85), u=(1.0, 4.0, 3.4, -.34, 1), s=(1.2, 2.2, .8, .04, 0), k=(.8, 3.0, 2.0, 0, 0))
if __name__ == '__main__':
    b = lambda n, f=1.: dict(zip(('atas', 'bawah', 'rahang', 'lebar', 'bulat'), np.array(BUNYI[n]) * f)); S = 1.7
    uji = {'Alin': [dict(), b('a'), b('i') | dict(senyum=.8, merem=.35, sipit=.6), b('o') | dict(alis=4, besar=.12), b('u') | dict(gx=-3.5, toleh=-5), dict(merem=1), b('é') | dict(senyum=1, sipit=1, alis=2), b('s') | dict(senyum=-.7, alis=3, miring=3, gx=3, besar=.1)],
           'Bu-Yati': [dict(), b('a') | dict(miring=-1.5), b('i'), b('o') | dict(alis=3), b('u') | dict(gx=3.5, toleh=6), dict(merem=1), dict(atas=2.6, bawah=5.4, rahang=2, lebar=.12, senyum=1, gigi=1, sipit=.5, alis=4, miring=3), dict(senyum=.75, alis=5, miring=4)]}
    B = []
    for n, L in uji.items():
        w = Wajah(n); c = w.d['mx']; y0 = 40 if n == 'Alin' else 100; Y, X = np.mgrid[0:330, 0:300].astype(np.float32); X, Y = (X - 150) / S + c, Y / S + y0; r = []
        for e in L: O = w.gambar(e, X, Y); r.append(O[..., :3] * 255 + np.array([96, 120, 110]) * (1 - O[..., 3:]))
        B.append(np.concatenate([np.concatenate(r[:4], 1), np.concatenate(r[4:], 1)], 0))
    tulis(np.concatenate(B, 0), sys.argv[1])
