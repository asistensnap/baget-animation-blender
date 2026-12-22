"""Alat potong yang dipakai semua karakter: lepas latar putih, cocokkan kepala besar, tambal, perbesar tajam."""
import subprocess, numpy as np; from dasar2d import *
def matte(J, kuat=60, terang=None, mata=None, rim=None, sempit=None):
    """terang = topeng baju berwarna hampir putih (tepinya dibuat lebih tegas). mata = topeng yang tidak boleh dilubangi."""
    k = 255 - J.min(2); luar = banjir(k < 13)
    if mata is not None:                                    # putih yang terkurung (sela tangan, anting, sela rambut) ikut dilepas
        sisa = (k < 9) & ~luar & ~mata; benih = lebar(~lebar(~sisa, 1), 2) & sisa; luar = luar | benih | (sisa & sempit if sempit is not None else False)
    if terang is not None:
        a = np.where(lebar(luar, 4), np.clip((k - 9) / kuat, 0, 1), 1); b = np.clip((kabur(k.astype(np.float32), .7) - 8) / 12, 0, 1); b = np.clip((kabur(b, 1.0) - .3) / .45, 0, 1); a = np.where(terang, b, a); a[luar & ~lebar(~luar, 2)] = 0; w = np.where(terang, .35, .06)[..., None]; F = np.clip((J - (1 - a[..., None]) * 253) / np.maximum(a[..., None], w), 0, 255)
        inti = (a > .97) & ~lebar(luar, 2); s = kabur(inti.astype(np.float32), 1.5); t = kabur(F * inti[..., None], 1.5) / np.maximum(s, 1e-3)[..., None]; q = lebar(luar, 3) & (s > .02); u = np.where(terang, .1, .45)[..., None]; F = np.where(q[..., None], u * F + (1 - u) * t, F)
        if rim is not None: p = lebar(luar, 14) & ~terang & (~mata if mata is not None else True); a = np.where(p, np.minimum(a, np.clip((246 - kabur(J, .5).min(2)) / 34, 0, 1)), a); g = kabur((lebar(luar, 6) & ~terang).astype(np.float32), 1.5)[..., None]; F = F * (1 - g) + np.minimum(F, np.array(rim, np.float32)) * g   # tepi rambut tidak putih menyala
        return F, a
    k = 255 - J.min(2); a = np.where(lebar(luar, 4), np.clip((k - 9) / kuat, 0, 1), 1); a[luar & ~lebar(~luar, 2)] = 0; F = np.clip((J - (1 - a[..., None]) * 253) / np.maximum(a[..., None], .06), 0, 255)
    inti = (a > .97) & ~lebar(luar, 2); s = kabur(inti.astype(np.float32), 1.5); t = kabur(F * inti[..., None], 1.5) / np.maximum(s, 1e-3)[..., None]; q = lebar(luar, 3) & (s > .02); F[q] = .45 * F[q] + .55 * t[q]; return F, a
def ambil(A, y, x):
    y0 = np.clip(np.floor(y).astype(int), 0, A.shape[0] - 2); x0 = np.clip(np.floor(x).astype(int), 0, A.shape[1] - 2); fy, fx = np.clip(y - y0, 0, 1)[..., None], np.clip(x - x0, 0, 1)[..., None]; return (A[y0, x0] * (1 - fx) + A[y0, x0 + 1] * fx) * (1 - fy) + (A[y0 + 1, x0] * (1 - fx) + A[y0 + 1, x0 + 1] * fx) * fy
def cocokkan(H, I, m):
    """Cari ukuran & geseran supaya gambar besar H pas dengan gambar kecil I di daerah m: H(y*s+ty, x*s+tx) = I(y, x)."""
    Hk = kabur(H, .8); my, mx = [v.astype(np.float32) for v in np.nonzero(m)]; T = I[m]; biaya = lambda s, ty, tx: np.abs(ambil(Hk, my * s + ty, mx * s + tx) - T).mean(); cy, cx = my.mean(), mx.mean(); hy, hx = H.shape[0] / 2, H.shape[1] / 2
    b = min((biaya(s, hy - cy * s + dy, hx - cx * s + dx), s, hy - cy * s + dy, hx - cx * s + dx) for s in np.arange(1.5, 2.05, .05) for dy in range(-90, 91, 9) for dx in range(-60, 61, 8))
    for ls, lt in ((.03, 4), (.01, 1.5), (.004, .6), (.002, .3)):
        for _ in range(40):
            c = min((biaya(b[1] + i * ls, b[2] - i * ls * cy + j * lt, b[3] - i * ls * cx + k * lt), b[1] + i * ls, b[2] - i * ls * cy + j * lt, b[3] - i * ls * cx + k * lt) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1))
            if c[0] >= b[0] - 1e-6: break
            b = c
    print('kepala: beda %.1f ukuran %.3f geser %.1f %.1f' % b); return b[1:]
def tepi_bersih(A, m, kuat=.55): k = m < .6; s = kabur((~k).astype(np.float32), 1.4); t = kabur(A * (~k)[..., None], 1.4) / np.maximum(s, 1e-3)[..., None]; g = lebar(k, 2) & (s > .02); A = A.copy(); A[g] = (1 - kuat) * A[g] + kuat * t[g]; return A
def tajamkan(c, d=1.4):
    """Rapatkan tepi (warp sharp): tepi jadi tegas tanpa garis putih."""
    L = kabur(c.mean(2), 1.0); gy, gx = np.gradient(L); m = kabur(np.minimum(np.hypot(gy, gx) * 14, 1), 1.6); my, mx = np.gradient(m); f = d / max(np.percentile(np.hypot(my, mx), 99.5), 1e-4); y, x = np.mgrid[0:c.shape[0], 0:c.shape[1]].astype(np.float32); return ambil(c, np.clip(y - my * f, 0, c.shape[0] - 1), np.clip(x - mx * f, 0, c.shape[1] - 1))
def besar(v, K=2, tajam=.4, warp=0):
    """RGBA 0..255 -> K kali lebih besar (lanczos), tepi bersih, dipertajam."""
    h, w = v.shape[:2]; v = v.astype(np.float32) / 255; al = v[..., 3:]; n = kabur(v[..., :3] * al, 2) / np.maximum(kabur(al, 2), 1e-4); c = np.where(al > .02, v[..., :3], n); o = []
    for z in (c, np.repeat(al, 3, 2)): o.append(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb48le','-s',f'{w}x{h}','-i','-','-vf',f'scale=iw*{K}:ih*{K}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb48le','-'], input=(np.clip(z, 0, 1) * 65535).astype('<u2').tobytes(), capture_output=True, check=True).stdout, '<u2').reshape(h * K, w * K, 3).astype(np.float32) / 65535)
    c, al = o
    if warp: c = tajamkan(c, warp)
    c = np.clip(c + tajam * (c - kabur(c, .75 * K)), 0, 1); return np.dstack([c, al[..., :1]]).astype(np.float32) * 255
def periksa(L, p):
    h = max(v.shape[0] for v in L); o = []
    for v in L: Y, X = np.mgrid[0:h, 0:v.shape[1]]; k = np.where(((X // 16 + Y // 16) % 2)[..., None] > 0, 90., 150.); z = np.zeros((h, v.shape[1], 4), np.float32); z[:v.shape[0]] = v; o.append(z[..., :3] * z[..., 3:] / 255 + k * (1 - z[..., 3:] / 255))
    tulis(np.concatenate(o, 1), p)
