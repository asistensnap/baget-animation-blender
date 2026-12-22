"""Tekstur rapat: gambar diperbesar sekali di awal, lalu tiap titik cukup diambil satu piksel (jauh lebih cepat, hasil sama)."""
import os, subprocess, hashlib, numpy as np
SIMPAN = os.environ.get('SIMPAN', os.path.join(os.environ.get('TEMP', '.'), 'rig2d-tekstur'))
class Tekstur:
    def __init__(s, v, k, geser, U=3):
        """v = RGBA uint8 (tidak premultiplied), k = piksel per satuan, geser = tambahan indeks."""
        s.dasar = v; s.k, s.g, s.U = k, geser, U; h, w = v.shape[:2]; os.makedirs(SIMPAN, exist_ok=True); f = f'{SIMPAN}/{hashlib.md5(v.tobytes()).hexdigest()}-{U}.npy'
        if not os.path.exists(f):
            p = v.astype(np.float32); p[..., :3] *= p[..., 3:] / 255; p = np.clip(p + .5, 0, 255).astype(np.uint8); o = []
            for q in (p[..., :3], np.repeat(p[..., 3:], 3, 2)): o.append(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-','-vf',f'scale={w*U}:{h*U}:flags=bicubic+accurate_rnd+full_chroma_int','-f','rawvideo','-pix_fmt','rgb24','-'], input=np.ascontiguousarray(q).tobytes(), capture_output=True, check=True).stdout, np.uint8).reshape(h * U, w * U, 3))
            t = np.dstack([np.minimum(o[0], o[1]), o[1][..., 0]]); t[0] = t[-1] = 0; t[:, 0] = t[:, -1] = 0; tmp = f'{f}.{os.getpid()}.npy'; np.save(tmp, t)
            try: os.replace(tmp, f)
            except OSError: os.remove(tmp)
        t = np.load(f); s.H, s.W = t.shape[:2]; s.T = np.ascontiguousarray(t).view(np.uint32).reshape(-1)
    def __getitem__(s, i): v = s.dasar.astype(np.float32) / 255; v[..., :3] *= v[..., 3:]; return v[i]
    def ambil(s, x, y):
        a = s.k * s.U; i = np.clip(x * a + (s.g + .5) * s.U, 0, s.W - 1).astype(np.int32); j = np.clip(y * a + (s.gy + .5 if hasattr(s, 'gy') else s.g + .5) * s.U, 0, s.H - 1).astype(np.int32); j *= s.W; j += i; o = s.T.take(j).view(np.uint8).reshape(x.shape + (4,)).astype(np.float32); o *= 1 / 255; return o
    def ambil8(s, x, y, P=48):
        """Sama dengan ambil, tetapi keluar uint8 dan dihitung per pita supaya hemat memori."""
        o = np.empty(x.shape + (4,), np.uint8); a = np.float32(s.k * s.U); gx = np.float32((s.g + .5) * s.U); gy = np.float32((getattr(s, 'gy', s.g) + .5) * s.U)
        for r in range(0, len(x), P): i = np.clip(x[r:r + P] * a + gx, 0, s.W - 1).astype(np.int32); j = np.clip(y[r:r + P] * a + gy, 0, s.H - 1).astype(np.int32); j *= s.W; j += i; o[r:r + P] = s.T.take(j).view(np.uint8).reshape(j.shape + (4,))
        return o
