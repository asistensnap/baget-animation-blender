"""Fungsi hitung bentuk (hanya numpy), dipakai di notebook Kaggle dan diuji di PC."""
import numpy as np


def titik_permukaan(V, F, n=200000, seed=0):
    r = np.random.default_rng(seed); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    luas = np.linalg.norm(np.cross(b - a, c - a), axis=1); f = r.choice(len(F), n, p=luas / luas.sum())
    u, v = r.random(n), r.random(n); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
    return a[f] + u[:, None] * (b[f] - a[f]) + v[:, None] * (c[f] - a[f])


def siluet(P, arah, N=128):
    """arah: depan (dilihat dari +Z) atau kiri (wajah menghadap kiri gambar)."""
    x = P[:, 0] if arah == 'depan' else -P[:, 2]; y = P[:, 1]; h = np.ptp(y)
    i = ((y.max() - y) / h * (N - 1)).astype(int); j = ((x - (x.max() + x.min()) / 2) / h * (N - 1) + N / 2).astype(int)
    M = np.zeros((N, N), bool); M[i, np.clip(j, 0, N - 1)] = True; return M


def siluet_gambar(A, N=128):
    b, k = np.where(A); y0, y1, x0, x1 = b.min(), b.max(), k.min(), k.max(); h = y1 - y0
    M = np.zeros((N, N), bool); g = np.arange(N); yy = np.clip((y0 + g / (N - 1) * h).astype(int), 0, A.shape[0] - 1)
    xx = ((g - N / 2) / (N - 1) * h + (x0 + x1) / 2).astype(int); ok = (xx >= 0) & (xx < A.shape[1])
    M[:, ok] = A[np.ix_(yy, xx[ok])]; return M


def iou(a, b):
    return (a & b).sum() / max(1, (a | b).sum())


def putar_y(V, k):
    t = k * np.pi / 2; c, s = np.cos(t), np.sin(t); return V @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]).T


def luruskan(V, F, depan, kiri, tinggi):
    """Coba 4 arah hadap, pilih yang siluet depan dan sampingnya paling cocok, lalu jadikan meter."""
    P = titik_permukaan(V, F); D, K = siluet_gambar(depan), siluet_gambar(kiri)
    nilai = [(iou(siluet(putar_y(P, k), 'depan'), D) + iou(siluet(putar_y(P, k), 'kiri'), K)) / 2 for k in range(4)]
    k = int(np.argmax(nilai)); W = putar_y(V, k); a, b = W.min(0), W.max(0); s = tinggi / (b[1] - a[1])
    return (W - [(a[0] + b[0]) / 2, a[1], (a[2] + b[2]) / 2]) * s, k, nilai


def orang(R):
    """True = tokoh. Latar terang dan bayangan lantai yang tersambung ke tepi gambar dibuang."""
    R = R.astype(int); mx, mn = R.max(2), R.min(2); terang = (mn > 200) & (mx - mn < 22); L = np.zeros(terang.shape, bool)
    L[0], L[:, 0], L[:, -1], L[-1] = terang[0], terang[:, 0], terang[:, -1], terang[-1]
    while True:
        n = L.copy(); n[1:] |= L[:-1]; n[:-1] |= L[1:]; n[:, 1:] |= L[:, :-1]; n[:, :-1] |= L[:, 1:]; n &= terang
        if (n == L).all(): return ~L
        L = n


def lebarkan(R, A, langkah=60):
    """Tarik warna tepi tokoh ke luar supaya latar putih tidak ikut menempel di model."""
    A = A.copy(); A[1:-1, 1:-1] &= A[:-2, 1:-1] & A[2:, 1:-1] & A[1:-1, :-2] & A[1:-1, 2:]
    W, M = R.astype(float) * A[..., None], A.astype(float)
    for _ in range(langkah):
        s, m = np.zeros_like(W), np.zeros_like(M)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): s += np.roll(W, (dy, dx), (0, 1)); m += np.roll(M, (dy, dx), (0, 1))
        b = (M == 0) & (m > 0); W[b] = s[b] / m[b][:, None]; M[b] = 1
    W[M == 0] = R[A].mean(0); return W.round().astype(np.uint8)


def kotak(A):
    """Batas tokoh dalam 0..1: kiri, bawah, kanan, atas (atas = 1)."""
    b, k = np.where(A); h, w = A.shape; return [float(k.min() / w), float(1 - (b.max() + 1) / h), float((k.max() + 1) / w), float(1 - b.min() / h)]
