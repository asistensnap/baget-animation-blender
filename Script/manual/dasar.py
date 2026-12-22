import subprocess, numpy as np
V = __import__('os').path.expanduser('~/Desktop/Baget/Facebook/Emak Nyuruh Cari Kerja.mp4'); SP = __import__('os').path.expanduser('~/AppData/Local/Temp/claude/s/376918098696/scratchpad/uji5/')
W, H = 1440, 2560
PILIH = dict(tutup=5.17, I=6.13, E=4.72, A=5.05, O=6.55, U=6.72, R=6.30, merem=6.88)
def bingkai(t): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', V, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(H, W, 3)
def simpan(A, p, q=2): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{A.shape[1]}x{A.shape[0]}', '-i', '-', '-q:v', str(q), p], input=np.ascontiguousarray(np.clip(A, 0, 255).astype(np.uint8)).tobytes(), check=True)
def ambil(A, X, Y):
    h, w = A.shape[:2]; X = np.clip(X, 0, w - 1.001); Y = np.clip(Y, 0, h - 1.001); x, y = X.astype(np.int32), Y.astype(np.int32); fx, fy = (X - x).astype(np.float32), (Y - y).astype(np.float32); B = A.reshape(h * w, -1); i = y * w + x
    if A.ndim == 3: fx, fy = fx[..., None], fy[..., None]
    g = lambda k: B[k].astype(np.float32) if A.ndim == 3 else B[k][..., 0].astype(np.float32)
    return (g(i) * (1 - fx) + g(i + 1) * fx) * (1 - fy) + (g(i + w) * (1 - fx) + g(i + w + 1) * fx) * fy
def kecil(A, n): h, w = A.shape[0] // n * n, A.shape[1] // n * n; return A[:h, :w].reshape(h // n, n, w // n, n, -1).mean((1, 3)).squeeze()
def sejajar(D, S, kotak):
    """Cari geser, putar, skala supaya S pas dengan D di dalam kotak."""
    p = np.zeros(4); x0, y0, x1, y1 = kotak; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for n in (16, 8, 4, 2):
        d, s = kecil(D.mean(2), n), kecil(S.mean(2), n); gy, gx = np.gradient(s); yy, xx = np.mgrid[y0 // n:y1 // n, x0 // n:x1 // n].astype(float); u, v = xx * n + n / 2 - cx, yy * n + n / 2 - cy
        for _ in range(25):
            X, Y = (u * (1 + p[0]) - v * p[1] + p[2] + cx - n / 2) / n, (u * p[1] + v * (1 + p[0]) + p[3] + cy - n / 2) / n; r = ambil(s, X, Y) - d[yy.astype(int), xx.astype(int)]; a, b = ambil(gx, X, Y) / n, ambil(gy, X, Y) / n
            J = np.stack([a * u + b * v, -a * v + b * u, a, b], -1).reshape(-1, 4); r = r.ravel(); w = 1 / (1 + (r / 12) ** 2); dp = np.linalg.solve((J * w[:, None]).T @ J + np.diag([1e3, 1e3, 1e-3, 1e-3]), (J * w[:, None]).T @ r); p -= dp
            if np.abs(dp * [400, 400, 1, 1]).max() < 0.01: break
    return p, float(np.median(np.abs(r))), (cx, cy)
def terapkan(S, p, c):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = xx - c[0], yy - c[1]; return ambil(S, u * (1 + p[0]) - v * p[1] + p[2] + c[0], u * p[1] + v * (1 + p[0]) + p[3] + c[1])
