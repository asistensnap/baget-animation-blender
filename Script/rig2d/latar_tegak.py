"""Latar Gang Holiwud untuk layar tegak: gambar asli diperbesar, jalan di depannya diperpanjang ke bawah.  python latar_tegak.py <keluar.npz>"""
import sys, subprocess, numpy as np; from dasar2d import *
def buat(ke):
    w, h, L = 2486, 1421, 1990; d = subprocess.run(['ffmpeg','-v','error','-i','latar-gang-holiwud.png','-vf',f'scale={w}:{h}:flags=lanczos,unsharp=7:7:0.5:7:7:0','-f','rawvideo','-pix_fmt','rgb24','-'], capture_output=True, check=True).stdout; A = np.frombuffer(d, np.uint8).reshape(h, w, 3).astype(np.float32); y0 = 1385; n = L - y0; G = np.random.default_rng(3)
    dasar = kabur(A[1368:1412].mean(0)[None].repeat(3, 0), 90)[1]; yy = np.arange(n, dtype=np.float32)[:, None]; R = dasar[None] * (1.02 - .20 * ss(yy / n))[..., None]
    def riuh(sy, sx, k): v = kabur(G.normal(size=(n // k + 9, w // k + 9)).astype(np.float32), 1.0); ys = np.linspace(0, v.shape[0] - 2.01, n); xs = np.linspace(0, v.shape[1] - 2.01, w); a, b = ys.astype(int), xs.astype(int); fy, fx = (ys - a)[:, None], (xs - b)[None]; q = (v[a][:, b] * (1 - fx) + v[a][:, b + 1] * fx) * (1 - fy) + (v[a + 1][:, b] * (1 - fx) + v[a + 1][:, b + 1] * fx) * fy; return q / q.std()
    R += (riuh(1, 1, 3) * 3.0 + riuh(1, 1, 9) * 1.8 + riuh(1, 1, 80) * 3.2)[..., None] * np.array([1, .93, .85]); O = np.empty((L, w, 3), np.float32); O[:y0] = A[:y0]; O[y0:] = R; t = ss((np.arange(y0, h) - y0) / (h - y0))[:, None, None]; O[y0:h] = A[y0:h] * (1 - t) + O[y0:h] * t
    K = perkecil(O); B = [np.clip(v + .5, 0, 255).astype(np.uint8) for v in (O, kabur(O, 2.6), kabur(K, 9))]; np.savez(ke, tajam=B[0], agak=B[1], buram=B[2]); return B
if __name__ == '__main__': B = buat(sys.argv[1]); tulis(B[0][:, 795:1875].astype(np.float32), sys.argv[1] + '.png')
