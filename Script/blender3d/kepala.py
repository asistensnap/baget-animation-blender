"""Kepala 3D + bentuk ekspresi. Semua ekspresi = fungsi letak titik, jadi berlaku juga untuk alis, bulu mata, dan plester."""
import numpy as np
from pahat import Medan, ss, kurva, matriks, smax, smin
GA = lambda a, r: np.exp(-(a / r) ** 2)
class Kepala:
    def __init__(s, c, h=.8):
        s.c = c; M = s.M = Medan((-122, c['bawah'], -122), (122, 122, 142), h); M.loft(c['loft'], n=c.get('n', 2.3), zc=-10., k=1); s.mx, s.R = c['mata'][0], c['R']; s.pm = np.array(c['mata'], float)
        for q in c['daging']:                                   # pipi, dagu, hidung: (jenis, titik, jari, k, tanda, simetris)
            jenis, P, r, k, t, sim = q
            for g in ((1, -1) if sim else (1,)):
                if jenis == 'bola': M.bola(np.array(P) * [g, 1, 1], r, k, t)
                else: M.rantai(np.array(P, float) * [g, 1, 1], r, k, t)
        for g in (1, -1):                                       # lekuk mata, lalu kelopak membungkus bola mata
            e = s.pm * [g, 1, 1]; L = c['lekuk']; M.bola(e + np.array(L[0]) * [g, 1, 1], L[1], L[2], '-'); M.bola(e, s.R + c['kelopak'], c.get('kl_k', 7.))
        if 'telinga' in c: s.telinga(**c['telinga'])
        s.parit(c['parit_awal']); s.w = c['mulut'][-1][0]
        # bibir
        T = np.linspace(-s.w, s.w, 25); yl = s.yl(T); q = np.clip(1 - (T / s.w) ** 2, 0, 1); b = c['bibir']
        za = np.nan_to_num(M.depan(T, yl + b['ta'] * .6)); zb = np.nan_to_num(M.depan(T, yl - b['tb'] * .6)); cup = 1 - .22 * np.exp(-(T / 4.) ** 2)
        M.rantai(np.stack([T, yl + b['ta'] * .62 * q ** .5 * cup + .3, za - b['ta'] * .45 + b['maju'] * q ** .7], 1), b['ta'] * (.30 + .52 * q ** .6), b['k'], kd=2.); M.rantai(np.stack([T, yl - b['tb'] * .66 * q ** .5 - .3, zb - b['tb'] * .42 + b['maju'] * .9 * q ** .7], 1), b['tb'] * (.25 + .60 * q ** .6), b['k'], kd=2.)
        s.zs = float(M.depan(0, s.yl(0.) + 2.)); s.celah = c.get('celah', 1.1); z0 = s.zs - 30
        def celah(x, y, z): d = np.abs(y - s.yl(x[:, 0, 0])[:, None, None]) - s.celah * np.clip(1 - (x / s.w) ** 2, 0, 1) ** .28; return np.maximum(np.maximum(d, np.abs(x) - s.w + .4), z0 - z)
        M.pakai(celah, [-s.w, min(yl) - 4, z0], [s.w, max(yl) + 4, 140], 1.3, '-'); M.bola((0, s.yl(0.) - 1, s.zs - b.get('rongga', 25)), (s.w * .92, 14, 19), 2., '-')
        s.zb = float(M.depan(0, s.yl(0.) - 4.)); s.parit(c['parit'])
        for g in (1, -1):                                       # celah mata (kelopak dijaga tetap tebal)
            e = s.pm * [g, 1, 1]; M.bola(e, s.R + 1.7, 1.)
            def almond(x, y, z): o = (x - e[0]) * g; q = o[:, 0, 0]; a = np.interp(q, *zip(*c['kel_atas'])); w = np.interp(q, *zip(*c['kel_bawah'])); d = np.maximum(y - e[1] - a[:, None, None], w[:, None, None] - y + e[1]) * .9; return np.maximum(np.maximum(np.maximum(d, o - c['kel_atas'][-1][0]), c['kel_atas'][0][0] - o), e[2] - 2 - z)
            M.pakai(almond, e - 22, e + [22, 22, 60], .9, '-'); M.bola(e, s.R + .3, .5, '-')
        s.V, s.Q = M.mesh()
    def telinga(s, pusat, buka, skala=1., k=3.):
        q = np.radians(buka); ea, eb, en = np.array([np.sin(q), 0, -np.cos(q)]), np.array([.10, 1, -.12]), np.array([np.cos(q), 0, np.sin(q)]); eb = eb / np.linalg.norm(eb); L = np.stack([ea, eb, en], 1)
        for g in (1, -1):
            F = np.diag([g, 1, 1.]); T = lambda P: (np.array(pusat) + (np.array(P, float) * skala) @ L.T) @ F; M = s.M; R = F @ L; r = skala; b = lambda P, j, kk, t='+': M.bola(T([P])[0], np.array(j) * r, kk * r, t, R)
            b((-1, 1, -2.2), (15.5, 26, 4.2), 4); M.rantai(T([(-15, 10, -3), (-15, 21, 0), (-4, 28, 1.4), (9, 23.5, 1.6), (16, 10, 1.2), (14.5, -7, .8), (6, -20, .4), (-3, -28, 0)]), np.array([2.6, 3.4, 3.8, 3.9, 3.7, 3.4, 3.4, 3.4]) * r, 2.2 * r); b((-6.5, -24.5, -.6), (7.5, 7.5, 4.6), 4)
            b((-3.5, -6, 3), (7.6, 9.5, 5.6), 2.4, '-'); M.rantai(T([(-9, 14, 1.8), (1, 21, 2.2), (9, 16, 2.2), (10.5, 5, 2)]), 2.3 * r, 2. * r, '-'); M.rantai(T([(-8, 5, .4), (2, 11, 1.0), (7, 3, 1.2), (6, -10, 1.0), (0, -17, .8)]), 2.0 * r, 2.2 * r); b((-13, -4.5, 1.5), (4.2, 5.6, 4), 3)
    def parit(s, L):
        for P, r, k, dalam, sim in L:
            P = np.array(P, float); t = np.linspace(0, len(P) - 1, len(P) * 4); P = np.stack([np.interp(t, np.arange(len(P)), P[:, i]) for i in (0, 1)], 1)
            for g in ((1, -1) if sim else (1,)): z = np.nan_to_num(s.M.depan(P[:, 0] * g, P[:, 1])); f = np.sin(np.linspace(.12, np.pi - .12, len(P))) ** .6; s.M.rantai(np.stack([P[:, 0] * g, P[:, 1], z + r - dalam * f], 1), r, k, '-')
    def yl(s, x): m = s.c['mulut']; return kurva(m, np.minimum(np.abs(x), m[-1][0]))[..., 0]
    # ---------- ekspresi: V = titik asal, keluar geseran ----------
    def geser(s, nama, V, L=0):
        c = s.c; x, y, z = V.T; ax = np.abs(x); w = s.w; D = np.zeros_like(V); yl = s.yl(x); y0 = float(s.yl(0.)); yw = float(s.yl(w)); m = np.clip(1 - (x / w) ** 2, 0, 1); bw = y < yl; depan = ss((z - 25) / 40); sisi = np.ones_like(x) if not L else ss(x * L / 14 + .5); dalam = ss((s.zs - 9 - z) / 6) * (ax < w) * (np.abs(y - y0) < 20)
        if nama == 'tutup': q = m ** .28 * s.celah * .96; D[:, 1] = np.where(bw, q * (1 - ss((yl - y) / 9)), -q * (1 - ss((y - yl) / 9))) * (1 - dalam) * depan
        elif nama == 'rahang':
            v = yl - y + 15 * ss((ax - w * .92) / 16); g = ss(v / 21); wj = 1 - .72 * ss((ax - w) / c['pipi_l']); W = m ** .55 * (1 - g) * bw + wj * g * ss((yl + 14 - y) / 12); W = np.where(dalam * bw > .5, 1, W) * ss((y - c['dagu'] + 34) / 26); a = c.get('buka', 20) / (s.zs + 5) * W; q0, q1 = y + 12, z + 5; D[:, 1] = q0 * np.cos(a) - q1 * np.sin(a) - q0; D[:, 2] = (q0 * np.sin(a) + q1 * np.cos(a) - q1) * .8; D *= ss((z + 5) / 45)[:, None]
        elif nama == 'bawah': W = m ** .6 * (1 - ss((yl - y) / 17)) * bw * depan; D[:, 1] = -6 * W; D[:, 2] = -1.0 * W
        elif nama == 'atas': W = m ** .6 * (1 - ss((y - yl) / 15)) * ~bw * depan; D[:, 1] = 5 * W; D[:, 2] = .8 * W
        elif nama in ('lebar', 'kerucut'):
            f = GA(y - yl, 17) * (1 - ss((ax - w * 1.05) / 30)) * depan
            if nama == 'lebar': D[:, 0] = np.sign(x) * 6 * ss(ax / w) * f; D[:, 2] = -3.2 * ss(ax / w) * f
            else: D[:, 0] = -x * .46 * f; D[:, 2] = (6.5 * GA(x, w * .75) - 1 + 3.0 * ss(ax / w)) * f; D[:, 1] = (y - yl) * .22 * f * GA(y - yl, 9)
        elif nama in ('senyum', 'cemberut'):
            t = ss(ax / w * .92) ** 1.25; f = GA(y - yl, 19) * (1 - ss((ax - w) / 26)) * depan
            if nama == 'senyum': k = c['senyum']; D[:, 1] = (k[0] * t - .8 * (1 - t)) * f; D[:, 0] = np.sign(x) * k[1] * t * f; D[:, 2] = -k[1] * .55 * t * f; p = GA(ax - c['pipi'][0], 26) * GA(y - c['pipi'][1], 20) * depan; D[:, 1] += 4.2 * p; D[:, 2] += 3.2 * p; D[:, 0] += np.sign(x) * 1.0 * p
            else: D[:, 1] = -5.5 * t * f; D[:, 0] = np.sign(x) * .8 * t * f
        elif nama in ('alis_naik', 'alis_marah', 'alis_sedih'):
            bx, by = c['alis_p']; f = GA(ax - bx, 30) * GA(y - by, 15) * depan * ss((y - s.pm[1] - 7) / 9); i = ss((bx + 14 - ax) / 34)
            if nama == 'alis_naik': D[:, 1] = 7.5 * f
            elif nama == 'alis_marah': D[:, 1] = (-5.5 * i + 1.5 * (1 - i)) * f; D[:, 0] = -np.sign(x) * ss(ax / 12) * 2.2 * i * f; D[:, 2] = 1.2 * i * f
            else: D[:, 1] = (6.5 * i - 2.5 * (1 - i)) * f; D[:, 0] = -np.sign(x) * ss(ax / 12) * 1.2 * i * f
        elif nama in ('kedip50', 'kedip100', 'sipit', 'besar', 'lirik_atas', 'lirik_bawah'):
            for g in (1, -1):
                e = s.pm * [g, 1, 1]; q = V - e; r = np.linalg.norm(q, axis=1) + 1e-6; o = q[:, 0] * g; n = (r < s.R + 16) & (z > e[2] - 4); a = np.interp(o, *zip(*c['kel_atas'])); b = np.interp(o, *zip(*c['kel_bawah'])); el = np.arcsin(np.clip(q[:, 1] / r, -1, 1)); A, B = (np.arcsin(np.clip(v / (s.R + 1.2), -1, 1)) for v in (a, b)); tg = (el > (A + B) / 2); near = 1 - ss((r - s.R - 4) / 10); ujung = ss((c['kel_atas'][-1][0] + 5 - o) / 6) * ss((o - c['kel_atas'][0][0] + 5) / 6)
                C = B - (A - B) * .06; fa = (1 - ss((el - A) / .62)) * near * ujung * tg * n; fb = (1 - ss((B - el) / .45)) * near * ujung * ~tg * n
                da = dict(kedip50=.55, kedip100=1.0, sipit=.18, besar=-.16, lirik_atas=-.14, lirik_bawah=.30)[nama]; db = dict(kedip50=.04, kedip100=.12, sipit=.42, besar=-.05, lirik_atas=.06, lirik_bawah=-.10)[nama]
                d = -(A - C) * da * fa + (A - B) * db * fb; t = el + d; rr = np.where(d < -.05, np.maximum(r, s.R + .9 + .5 * (nama == 'kedip100')), r); h = np.sqrt(np.maximum(q[:, 0] ** 2 + q[:, 2] ** 2, 1e-6)); k = rr * np.cos(t) / h; P = np.stack([q[:, 0] * k, rr * np.sin(t), q[:, 2] * k], 1); ok = np.abs(d) > 1e-5; D[ok] += (P - q)[ok]
        return D * sisi[:, None] if L else D
def geser_bulu(K, nama, P, n=15):
    """Bulu mata berputar utuh bersama kelopak (memakai geseran pangkalnya), tidak melar."""
    A = P.reshape(-1, n, 3); a = A[:, :3].mean(1); g = np.where(a[:, 0] > 0, 1., -1.); e = K.pm * np.stack([g, g * 0 + 1, g * 0 + 1], 1); D = K.geser(nama, a); el = lambda q: np.arctan2(q[:, 1], q[:, 2]); q = a - e; s = el(q + D) - el(q); c, s = np.cos(s)[:, None], np.sin(s)[:, None]; r = lambda y, z: (y * c + z * s, z * c - y * s); Y, Z = r(A[..., 1] - e[:, 1:2], A[..., 2] - e[:, 2:3]); y0, z0 = r(q[:, 1:2], q[:, 2:3]); sisa = q + D - np.concatenate([q[:, :1], y0, z0], 1); B = np.stack([A[..., 0], Y + e[:, 1:2], Z + e[:, 2:3]], -1) + sisa[:, None]; return (B - A).reshape(-1, 3)
KUNCI = ['rahang', 'bawah', 'atas', 'lebar', 'kerucut', 'senyum', 'cemberut', 'alis_naik', 'alis_marah', 'alis_sedih', 'kedip50', 'kedip100', 'sipit', 'besar', 'lirik_atas', 'lirik_bawah']
