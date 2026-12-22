"""Alat dasar rig 2D: baca/tulis gambar lewat FFmpeg, poligon halus, pelebaran topeng, tambal tekstur."""
import subprocess, numpy as np
def baca(p, saring=None):
    w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', p], capture_output=True, text=True, check=True).stdout.strip().split(',')[:2])
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(h, w, 4).copy()
def tulis(A, p):
    A = np.ascontiguousarray(np.clip(A + .5, 0, 255).astype(np.uint8)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba' if A.shape[2] == 4 else 'rgb24', '-s', f'{A.shape[1]}x{A.shape[0]}', '-i', '-', '-q:v', '2', '-update', '1', '-frames:v', '1', p], input=A.tobytes(), check=True)
ss = lambda x: (lambda t: t * t * (3 - 2 * t))(np.clip(x, 0, 1))
def kabur(a, s):
    r = int(3 * s) + 1; k = np.exp(-np.arange(-r, r + 1) ** 2 / 2 / s / s); k /= k.sum(); o = np.pad(a.astype(np.float32), [(r, r), (r, r)] + [(0, 0)] * (a.ndim - 2), 'edge')
    o = sum(w * o[i:i + a.shape[0]] for i, w in enumerate(k)); return sum(w * o[:, i:i + a.shape[1]] for i, w in enumerate(k))
def poligon(P, h, w, n=4):
    """Topeng 0..1 dari titik-titik, tepinya halus (n x n contoh per piksel)."""
    P = np.array(P, float); o = np.zeros((h, w), np.float32); y0, y1 = max(0, int(P[:, 1].min()) - 1), min(h, int(P[:, 1].max()) + 2); Q = np.roll(P, -1, 0)
    for j in range(y0 * n, y1 * n):
        y = (j + .5) / n; m = (P[:, 1] <= y) != (Q[:, 1] <= y); xs = np.sort(P[m, 0] + (y - P[m, 1]) / (Q[m, 1] - P[m, 1]) * (Q[m, 0] - P[m, 0])); g = np.arange(w * n) / n + .5 / n; b = np.zeros(w * n, np.float32)
        for a, c in zip(xs[::2], xs[1::2]): b[(g >= a) & (g < c)] = 1
        o[j // n] += b.reshape(w, n).mean(1) / n
    return o
def lebar(m, r):
    m = m.astype(bool).copy()
    for i in range(r):
        q = m.copy(); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]
        if i % 2: q[1:, 1:] |= m[:-1, :-1]; q[:-1, :-1] |= m[1:, 1:]; q[1:, :-1] |= m[:-1, 1:]; q[:-1, 1:] |= m[1:, :-1]
        m = q
    return m
def banjir(boleh):
    """Daerah yang tersambung ke tepi gambar."""
    m = np.zeros_like(boleh); m[0], m[-1], m[:, 0], m[:, -1] = boleh[0], boleh[-1], boleh[:, 0], boleh[:, -1]; n = 0
    while m.sum() != n: 
        n = m.sum()
        for _ in range(12): m = lebar(m, 1) & boleh
    return m
def perkecil(A): h, w = A.shape[0] // 2 * 2, A.shape[1] // 2 * 2; return A[:h, :w].reshape(h // 2, 2, w // 2, 2, -1).mean((1, 3))
def tambal(I, lubang, sumber, tingkat=5, r=3, benih=1):
    """Isi lubang dengan potongan tekstur dari daerah sumber (PatchMatch, dari kasar ke halus)."""
    G = np.random.default_rng(benih); pir = [(I.astype(np.float32), lubang, sumber)]
    for _ in range(tingkat - 1): a, l, s = pir[-1]; pir.append((perkecil(a), perkecil(l[..., None].astype(np.float32))[..., 0] > .1, perkecil(s[..., None].astype(np.float32))[..., 0] > .97))
    H = None; N = None; d = np.array([(y, x) for y in range(-r, r + 1) for x in range(-r, r + 1)])
    for t, (A, L, S) in enumerate(pir[::-1]):
        A = A.copy(); h, w = L.shape; S = S & ~L; sah = ~lebar(~S, r * 2); sah[:r] = sah[-r:] = False; sah[:, :r] = sah[:, -r:] = False; sy, sx = np.nonzero(sah); yy, xx = np.nonzero(lebar(L, r)); k = (yy >= r) & (yy < h - r) & (xx >= r) & (xx < w - r); yy, xx = yy[k], xx[k]
        if H is None: A[L] = A[S & lebar(L, 8)].mean(0) if (S & lebar(L, 8)).any() else A[S].mean(0); c = G.integers(len(sy), size=len(yy)); ny, nx = sy[c], sx[c]
        else:
            Hu = np.repeat(np.repeat(H, 2, 0), 2, 1); Hu = np.pad(Hu, [(0, max(0, h - Hu.shape[0])), (0, max(0, w - Hu.shape[1])), (0, 0)], 'edge')[:h, :w]; A[L] = Hu[L]; oy, ox = np.minimum(yy // 2, N.shape[0] - 1), np.minimum(xx // 2, N.shape[1] - 1); ny, nx = N[oy, ox, 0] * 2 + yy % 2, N[oy, ox, 1] * 2 + xx % 2
        ny, nx = np.clip(ny, r, h - r - 1), np.clip(nx, r, w - r - 1); b = ~sah[ny, nx]; c = G.integers(len(sy), size=b.sum()); ny[b], nx[b] = sy[c], sx[c]
        for em in range(5 if t < tingkat - 1 else 2):
            T = A[yy[:, None] + d[:, 0], xx[:, None] + d[:, 1]]; bobot = np.where(L[yy[:, None] + d[:, 0], xx[:, None] + d[:, 1]], .5, 1.5)[..., None]
            biaya = lambda y, x: (((A[y[:, None] + d[:, 0], x[:, None] + d[:, 1]] - T) ** 2) * bobot).mean((1, 2)); C = biaya(ny, nx); peta = np.full((h, w), -1); peta[yy, xx] = np.arange(len(yy))
            def coba(y, x):
                y, x = np.clip(y, r, h - r - 1), np.clip(x, r, w - r - 1); q = np.nonzero(sah[y, x])[0]
                if len(q): 
                    T_ = T[q]; v = (((A[y[q][:, None] + d[:, 0], x[q][:, None] + d[:, 1]] - T_) ** 2) * bobot[q]).mean((1, 2)); g = v < C[q]; q = q[g]; C[q] = v[g]; ny[q], nx[q] = y[q], x[q]
            for it in range(4):
                for dy, dx in ((0, -1), (-1, 0), (0, 1), (1, 0), (0, -4), (-4, 0), (0, 4), (4, 0)):
                    j = peta[np.clip(yy + dy, 0, h - 1), np.clip(xx + dx, 0, w - 1)]; ok = j >= 0; coba(np.where(ok, ny[j] - dy, ny), np.where(ok, nx[j] - dx, nx))
                R = max(h, w)
                while R > 1: coba(ny + G.integers(-R, R + 1, len(ny)), nx + G.integers(-R, R + 1, len(nx))); R //= 3
            W = np.exp(-C / (2 * max(np.percentile(C, 60), 1))) + 1e-4; jm = np.zeros((h, w, 3), np.float32); bb = np.zeros((h, w), np.float32)
            for (dy, dx) in d: g = W * np.exp(-(dy * dy + dx * dx) / (2 * (1.6 if t < tingkat - 1 else .8) ** 2)); np.add.at(jm, (yy + dy, xx + dx), A[ny + dy, nx + dx] * g[:, None]); np.add.at(bb, (yy + dy, xx + dx), g)
            A[L] = (jm / np.maximum(bb, 1e-6)[..., None])[L]
        H = A; N = np.zeros((h, w, 2), int); N[yy, xx] = np.stack([ny, nx], 1); q = N[..., 0] == 0; N[q] = np.stack(np.nonzero(q), 1)
    return H
