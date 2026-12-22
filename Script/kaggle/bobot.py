"""Memisahkan lengan dari badan dan menghitung bobot tulang (hanya numpy, sumbu Blender: X kiri tokoh, Y belakang, Z atas)."""
import numpy as np

# Potongan badan Bu Yati: tinggi, setengah lebar, depan, belakang (meter)
BADAN = np.array([[0.0, 0.245, 0.228, 0.224], [0.158, 0.245, 0.228, 0.224], [0.3, 0.249, 0.226, 0.23], [0.53, 0.247, 0.23, 0.234], [0.555, 0.253, 0.243, 0.247], [0.64, 0.251, 0.247, 0.247], [0.74, 0.242, 0.246, 0.236], [0.81, 0.222, 0.232, 0.212], [0.87, 0.189, 0.2, 0.184], [0.94, 0.193, 0.21, 0.195], [1.0, 0.198, 0.211, 0.207], [1.06, 0.196, 0.187, 0.204], [1.11, 0.188, 0.146, 0.187], [1.15, 0.163, 0.113, 0.168], [1.21, 0.108, 0.092, 0.135]])
KETIAK = 0.985  # di bawah tinggi ini lengan dan badan benar-benar dipisah


def halus(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def ke_garis(V, titik, jari):
    """Jarak ke rangkaian ruas, dikurangi jari-jari. Juga arah menjauh dari sumbu."""
    best = np.full(len(V), 9.0); arah = np.zeros_like(V)
    for (a, ra), (b, rb) in zip(zip(titik[:-1], jari[:-1]), zip(titik[1:], jari[1:])):
        a, b = np.asarray(a, float), np.asarray(b, float); t = np.clip((V - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); q = V - a - t[:, None] * (b - a); L = np.linalg.norm(q, axis=1); d = L - ra - t * (rb - ra)
        k = d < best; best[k] = d[k]; arah[k] = q[k] / np.maximum(L[k], 1e-6)[:, None]
    return best, arah


def ratakan(x, E, n):
    """Haluskan nilai per titik mengikuti sambungan mesh."""
    dg = np.maximum(np.bincount(E.ravel(), minlength=len(x)), 1)
    for _ in range(n): x = 0.5 * x + 0.5 * (np.bincount(E[:, 0], x[E[:, 1]], len(x)) + np.bincount(E[:, 1], x[E[:, 0]], len(x))) / dg
    return x


def nilai_lengan(V, N, E, P, warna=None):
    """> 0 berarti titik milik lengan, < 0 milik badan. P = letak tulang, warna = petunjuk +1 lengan / -1 badan."""
    x, y, z = V.T; s = np.where(x >= 0, 1.0, -1.0); M = V * np.c_[s, np.ones(len(V)), np.ones(len(V))]; NM = N * np.c_[s, np.ones(len(V)), np.ones(len(V))]
    c = lambda n: np.array(P[n + '_L'], float)
    da, ua = ke_garis(M, [c('upper_arm'), c('forearm'), c('hand'), c('middle_1'), c('middle_2') + [0, 0, -0.03]], [0.078, 0.055, 0.042, 0.04, 0.03])
    dj, uj = ke_garis(M, [c('hand'), c('thumb_1'), c('thumb_2'), c('thumb_2') + [-0.01, -0.012, -0.033]], [0.035, 0.02, 0.016, 0.013]); k = dj < da; da[k], ua[k] = dj[k], uj[k]
    hw, f, b = (np.interp(z, BADAN[:, 0], BADAN[:, i]) for i in (1, 2, 3))
    for i, tanda in ((f, -1), (b, 1)):  # kedalaman badan disesuaikan dengan mesh yang sebenarnya
        for z0 in np.arange(0.2, 1.1, 0.05):
            k = (np.abs(z - z0) < 0.025) & (np.abs(x) < 0.09)
            if k.sum() > 8: r = np.clip((y[k] * tanda).max() / np.interp(z0, BADAN[:, 0], BADAN[:, 2 if tanda < 0 else 3]), 0.8, 1.25); m = np.abs(z - z0) <= 0.025; i[m] *= r
    d = np.where(y < 0, f, b); r = (np.abs(x / hw) ** 2.3 + np.abs(y / d) ** 2.3) ** (1 / 2.3); db = (r - 1) * np.minimum(hw, d)
    ub = np.c_[M[:, 0] / hw ** 2, M[:, 1] / d ** 2, np.zeros(len(V))]; ub /= np.maximum(np.linalg.norm(ub, axis=1), 1e-6)[:, None]
    n = np.clip((db - da) / 0.018, -4, 4) + 1.0 * ((NM * ua).sum(1) - (NM * ub).sum(1))
    if warna is not None: n = n + 1.2 * warna
    n[(z < 0.47) | (z > 1.16)] = -4; return ratakan(n, E, 6)


def bobot(V, lengan, tulang, E):
    """Bobot per titik. lengan = 0/1 per titik. tulang = {nama: (pangkal, ujung)}. Hasil {nama: larik}."""
    x, y, z = V.T; ax = np.abs(x); W = {n: np.zeros(len(V)) for n in tulang if n != 'root'}; tinggi = halus(0.95, 1.06, z)
    a = np.where(lengan > 0.5, 1 - tinggi * (1 - halus(0.135, 0.235, ax)), tinggi * halus(0.135, 0.235, ax)) * (1 - halus(1.18, 1.24, z))
    kpl = halus(1.137, 1.197, z) * (1 - halus(0.12, 0.16, ax) * (1 - halus(1.19, 1.23, z))); a = ratakan(a, E, 40) * (1 - kpl); a[a < 0.003] = 0  # peralihan halus di ketiak dan bahu
    # Badan menurut tinggi
    lhr = halus(1.072, 1.132, z) * (1 - halus(0.10, 0.17, ax)); p, q = halus(0.66, 0.86, z), halus(0.88, 1.02, z); b = 1 - a
    W['head'] += b * kpl; b = b * (1 - kpl); W['neck'] += b * lhr; b = b * (1 - lhr)
    bahu = 0.5 * halus(0.06, 0.16, ax) * halus(1.0, 1.1, z); W['shoulder_L'] += b * q * bahu * (x > 0); W['shoulder_R'] += b * q * bahu * (x <= 0); W['chest'] += b * p * q * (1 - bahu); W['spine'] += b * p * (1 - q)
    sisa = b * (1 - p); k, l, t = 0.74 * halus(0.0, 0.3, 0.6 - z), halus(-0.21, 0.21, x), 0.05 * halus(0.0, 0.12, 0.36 - z)
    rok = (np.abs(x / 0.245) ** 2.3 + np.abs(y / 0.226) ** 2.3) ** (1 / 2.3)  # 1 = tepat di kain rok
    kaki, lk, tp = np.maximum(halus(0.0, 0.03, 0.18 - z) * (1 - halus(0.7, 0.86, rok)), halus(0.0, 0.02, 0.13 - z)), halus(-0.03, 0.03, x), halus(0.0, 0.05, 0.11 - z)  # di bawah rok
    W['hips'] += sisa * (1 - kaki) * (1 - k)
    for s, m, n in (('L', l, lk), ('R', 1 - l, 1 - lk)):
        W[f'thigh_{s}'] += sisa * (1 - kaki) * k * m * (1 - t); W[f'shin_{s}'] += sisa * ((1 - kaki) * k * m * t + kaki * n * (1 - tp)); W[f'foot_{s}'] += sisa * kaki * n * tp
        # Lengan: atas, bawah, lalu telapak dan jari
        c = lambda nm: np.asarray(tulang[f'{nm}_{s}'][0], float); A, B, C = c('upper_arm'), c('forearm'), c('hand'); i = np.nonzero((a > 0) & ((x > 0) == (s == 'L')))[0]
        if not len(i): continue
        Q = V[i]; u1, u2 = (B - A) / np.linalg.norm(B - A), (C - B) / np.linalg.norm(C - B); siku = halus(-0.045, 0.045, (Q - B) @ ((u1 + u2) / np.linalg.norm(u1 + u2))); prg = halus(-0.03, 0.03, (Q - C) @ u2)
        W[f'upper_arm_{s}'][i] += a[i] * (1 - siku); W[f'forearm_{s}'][i] += a[i] * siku * (1 - prg)
        nm = [f'hand_{s}'] + [f'{j}_{o}_{s}' for j in ('thumb', 'index', 'middle', 'ring', 'pinky') for o in (1, 2)]; J = []
        for n_ in nm:
            g, h = (np.asarray(v, float) for v in tulang[n_]); h = c('middle_1') if n_ == f'hand_{s}' else h; t_ = np.clip((Q - g) @ (h - g) / ((h - g) @ (h - g)), 0, 1); J.append(np.linalg.norm(Q - g - t_[:, None] * (h - g), axis=1))
        R = 1 / (np.array(J).T + 0.004) ** 5; R[R < np.sort(R, 1)[:, [-3]]] = 0; R /= R.sum(1, keepdims=True)
        for j, n_ in enumerate(nm): W[n_][i] += a[i] * siku * prg * R[:, j]
    T = sum(W.values()); assert T.min() > 0.98 and T.max() < 1.02, (T.min(), T.max()); return W


def bersihkan(L, E, kecil=300):
    """Gabungkan pulau kecil yang salah label ke tetangganya."""
    L = L.copy(); t = [[] for _ in L]
    for a, b in E[L[E[:, 0]] == L[E[:, 1]]].tolist(): t[a].append(b); t[b].append(a)
    lihat = np.zeros(len(L), bool)
    for i in range(len(L)):
        if lihat[i]: continue
        lihat[i] = True; isi = [i]
        for q in isi:
            for w in t[q]:
                if not lihat[w]: lihat[w] = True; isi.append(w)
        if len(isi) < kecil: L[isi] = 1 - L[isi]
    return L


def warna_titik(V, N, depan, belakang, KT, lo, hi):
    """Petunjuk dari gambar: kain hijau atau rok cokelat = -1 (badan), kulit di depan rok = +1 (lengan)."""
    h = np.zeros(len(V)); fz = (V[:, 2] - lo[2]) / (hi[2] - lo[2]); fx = (V[:, 0] - lo[0]) / (hi[0] - lo[0])
    for A, k, f, m in ((depan, KT['depan'], fx, N[:, 1] < -0.3), (belakang, KT['belakang'], 1 - fx, N[:, 1] > 0.3)):
        t, l = A.shape[:2]; C = A[np.clip(((k[1] + fz * (k[3] - k[1])) * t).astype(int), 0, t - 1), np.clip(((k[0] + f * (k[2] - k[0])) * l).astype(int), 0, l - 1), :3] * 255; R, G = C[:, 0], C[:, 1]
        m = m & (V[:, 2] < 0.92) & (np.abs(V[:, 0]) > 0.15); kain = (G > R * 0.93) | ((R < 125) & (R - G < 45)); h[m & kain] = -1; h[m & ~kain & (R - G > 45) & (V[:, 2] < 0.53)] = 1
    return h


def gambar_badan(A, k, belakang, kb, samping, tinggi):
    """Versi gambar tanpa lengan, untuk mewarnai badan di balik lengan. Baris 0 = bawah."""
    H = A.copy(); t, l = A.shape[:2]; tb, lb = belakang.shape[:2]; pm = (k[3] - k[1]) * t / tinggi; pb = (kb[3] - kb[1]) * tb / tinggi; j = np.arange(l); c = (k[0] + k[2]) / 2 * l
    for i in range(t):
        f = ((i + 0.5) / t - k[1]) / (k[3] - k[1]); z = f * tinggi; w = float(halus(0.40, 0.44, z) * (1 - halus(1.0, 1.06, z) if samping else 1 - halus(0.92, 0.97, z)))
        if w <= 0: continue
        o = (j + 0.5 - c) / pm
        if samping:
            o = np.abs((o + 0.15) % 0.6 - 0.3) - 0.15; bb = belakang[min(tb - 1, max(0, int((kb[1] + f * (kb[3] - kb[1])) * tb)))]; isi = bb[np.clip(((kb[0] + kb[2]) / 2 * lb + o * pb).astype(int), 0, lb - 1)]
        else:
            b = np.interp(z, BADAN[:, 0], BADAN[:, 1]) - 0.025; o = np.where(np.abs(o) > b, np.sign(o) * np.maximum(2 * b - np.abs(o), 0), o); isi = A[i, np.clip((c + o * pm).astype(int), 0, l - 1)]
        H[i] = A[i] * (1 - w) + isi * w
    return H
