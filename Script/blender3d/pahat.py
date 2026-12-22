"""Alat pahat 3D: bentuk dari medan jarak (SDF) di kisi, lalu jadi mesh lewat OpenVDB bawaan Blender.
Satuan u = 1 piksel gambar close-up resmi. x = ke kanan penonton, y = ke atas, z = ke depan."""
import numpy as np
f32 = np.float32
def ss(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def kurva(P, x):
    """Kurva halus (Catmull-Rom monoton per kolom) lewat baris [x, a, b, ...]."""
    P = np.array(sorted(map(tuple, P)), float); X, V = P[:, 0], P[:, 1:]; d = np.diff(V, axis=0) / np.diff(X)[:, None]; m = np.vstack([d[:1], (d[:-1] + d[1:]) / 2, d[-1:]]); m[1:-1][d[:-1] * d[1:] <= 0] = 0
    q = np.clip(np.asarray(x, float), X[0], X[-1]); i = np.clip(np.searchsorted(X, q, 'right') - 1, 0, len(X) - 2); h = (X[i + 1] - X[i]); t = ((q - X[i]) / h)[..., None]; h = h[..., None]
    return ((2*t**3 - 3*t**2 + 1) * V[i] + (t**3 - 2*t**2 + t) * h * m[i] + (-2*t**3 + 3*t**2) * V[i + 1] + (t**3 - t**2) * h * m[i + 1])
def matriks(rx=0, ry=0, rz=0):
    a, b, c = np.radians([rx, ry, rz]); X = np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); Y = np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]); Z = np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]); return Z @ Y @ X
class Medan:
    def __init__(s, lo, hi, h=1.):
        s.lo, s.h = np.array(lo, float), h; s.n = np.ceil((np.array(hi, float) - s.lo) / h).astype(int) + 1; s.D = np.full(s.n, 60., f32); s.G = [(s.lo[i] + np.arange(s.n[i]) * h).astype(f32) for i in range(3)]
    def potong(s, a, b):
        i = np.clip(np.floor((np.array(a) - s.lo) / s.h).astype(int), 0, s.n); j = np.clip(np.ceil((np.array(b) - s.lo) / s.h).astype(int) + 1, 0, s.n); return tuple(slice(p, q) for p, q in zip(i, j))
    def kisi(s, K): return s.G[0][K[0]][:, None, None], s.G[1][K[1]][None, :, None], s.G[2][K[2]][None, None, :]
    def pakai(s, f, a, b, k, cara='+'):
        K = s.potong(np.array(a) - k - 2 * s.h, np.array(b) + k + 2 * s.h)
        if any(q.stop <= q.start for q in K): return s
        d = f(*s.kisi(K)).astype(f32); D = s.D[K]; s.D[K] = smin(D, d, k) if cara == '+' else smax(D, -d, k); return s
    def bola(s, c, r, k=4., cara='+', M=None):
        """Elipsoid; r = angka atau (rx, ry, rz); M = putaran."""
        r = np.broadcast_to(np.array(r, float), 3).astype(f32); c = np.array(c, float).astype(f32); R = r.max()
        def f(x, y, z):
            p = [x - c[0], y - c[1], z - c[2]]
            if M is not None: q = M.T.astype(f32); p = [q[i, 0] * p[0] + q[i, 1] * p[1] + q[i, 2] * p[2] for i in range(3)]
            a = sum((p[i] / r[i]) ** 2 for i in range(3)); b = sum((p[i] / r[i] ** 2) ** 2 for i in range(3)); a = np.sqrt(a); return a * (a - 1) / np.sqrt(b + 1e-9)
        return s.pakai(f, c - R, c + R, k, cara)
    def rantai(s, P, r, k=4., cara='+', kd=None):
        """Tabung lewat titik-titik P; r = jari-jari (angka atau per titik)."""
        P = np.array(P, float); r = np.broadcast_to(np.array(r, float), len(P)); R = r.max()
        def f(x, y, z):
            o = None
            for a, b, ra, rb in zip(P, P[1:], r, r[1:]):
                e = b - a; t = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1] + (z - a[2]) * e[2]) / (e @ e + 1e-9), 0, 1).astype(f32); d = np.sqrt((x - a[0] - t * e[0]) ** 2 + (y - a[1] - t * e[1]) ** 2 + (z - a[2] - t * e[2]) ** 2) - (ra + (rb - ra) * t); o = d if o is None else (np.minimum(o, d) if not kd else smin(o, d, kd))
            return o
        return s.pakai(f, P.min(0) - R, P.max(0) + R, k, cara)
    def loft(s, T, n=2.3, zc=-10., k=4., cara='+', xc=0., tutup=True):
        """Bentuk dari tabel [y, setengah lebar, z depan, z belakang] (cocok dengan siluet depan dan samping)."""
        T = np.array(sorted(T), float); y0, y1 = T[0, 0], T[-1, 0]; V = kurva(T, s.G[1]).astype(f32); m = np.abs(T[:, 1:]).max()
        w, zf, zb = V[:, 0], V[:, 1], V[:, 2]; K = s.potong([xc - m - k - 3, y0 - k - 3, -m - k - 3], [xc + m + k + 3, y1 + k + 3, m + k + 3]); x, y, z = s.kisi(K); w, zf, zb = (q[K[1]][None, :, None] for q in (w, zf, zb)); q = np.where(z > zc, (z - zc) / (zf - zc), (zc - z) / (zc - zb)); r = (np.abs((x - xc) / w) ** n + np.abs(q) ** n) ** (1 / n); d = (r - 1) * np.minimum(w, (zf - zb) / 2) * .92
        if tutup: d = smax(d, np.maximum(y - y1, y0 - y), 3)
        D = s.D[K]; s.D[K] = smin(D, d.astype(f32), k) if cara == '+' else smax(D, -d.astype(f32), k); return s
    def depan(s, x, y, arah=1):
        """z permukaan terdepan di (x, y)."""
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); a = (x - s.lo[0]) / s.h; b = (y - s.lo[1]) / s.h; i = np.clip(a.astype(int), 0, s.n[0] - 2); j = np.clip(b.astype(int), 0, s.n[1] - 2); u, v = (a - i)[..., None], (b - j)[..., None]; c = (s.D[i, j] * (1 - u) + s.D[i + 1, j] * u) * (1 - v) + (s.D[i, j + 1] * (1 - u) + s.D[i + 1, j + 1] * u) * v
        if arah < 0: c = c[..., ::-1]
        m = c < 0; n = c.shape[-1]; t = n - 1 - np.argmax(m[..., ::-1], -1); t = np.clip(t, 0, n - 2); d0 = np.take_along_axis(c, t[..., None], -1)[..., 0]; d1 = np.take_along_axis(c, t[..., None] + 1, -1)[..., 0]; g = t + d0 / (d0 - d1 - 1e-9); g = np.where(m.any(-1), g, np.nan); return s.lo[2] + (g if arah > 0 else n - 1 - g) * s.h
    def nilai(s, P):
        """Jarak di titik-titik P (n,3)."""
        q = ((P - s.lo) / s.h).astype(f32); i = np.clip(q.astype(np.int32), 0, (s.n - 2).astype(np.int32)); t = q - i; F = s.D.reshape(-1); sx, sy = int(s.n[1] * s.n[2]), int(s.n[2]); k = i[:, 0].astype(np.int64) * sx + i[:, 1] * sy + i[:, 2]; u, v, w = t.T; g = lambda m: F[k + m] * (1 - w) + F[k + m + 1] * w
        return ((g(0) * (1 - v) + g(sy) * v) * (1 - u) + (g(sx) * (1 - v) + g(sx + sy) * v) * u)
    def normal(s, P, e=1.): N = np.stack([s.nilai(P + np.eye(3)[i] * e) - s.nilai(P - np.eye(3)[i] * e) for i in range(3)], 1); return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
    def tempel(s, P, jarak=0., n=6):
        """Tarik titik ke permukaan (+jarak)."""
        P = P.copy()
        for _ in range(n): P -= s.normal(P) * (s.nilai(P) - jarak)[:, None] * .9
        return P
    def halus(s, n=1):
        for _ in range(n):
            for ax in range(3): a = np.moveaxis(s.D, ax, 0); a[1:-1] = (a[:-2] + 2 * a[1:-1] + a[2:]) * .25
        return s
    def mesh(s):
        import openvdb as vdb
        g = vdb.FloatGrid(4.); g.copyFromArray(np.ascontiguousarray(np.clip(s.D, -4, 4))); g.gridClass = vdb.GridClass.LEVEL_SET; V, Q = g.convertToQuads(isovalue=0.) if hasattr(g, 'convertToQuads') else g.convertToPolygons()[::2]; V = np.array(V, float) * s.h + s.lo; Q = np.array(Q)
        for _ in range(4): P = V - s.normal(V, .6 * s.h) * s.nilai(V)[:, None] * .7; V = P
        return V, Q[:, ::-1]
