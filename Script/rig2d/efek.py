"""Tambah suara langkah dan desir kamera (dibuat sendiri, pelan) di bawah suara tokoh.
   python efek.py <waktu.json> <suara.wav|-> <keluar.wav>     (- = tanpa suara tokoh)"""
import sys, subprocess, numpy as np
import film_short as F
SR = 48000; R = np.random.default_rng(3); n = int(F.AKHIR * SR); J = np.zeros(n)
def saring(x, a, b): f = np.fft.rfft(x); hz = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f * (1 / (1 + (a / np.maximum(hz, 1)) ** 4)) * (1 / (1 + (hz / b) ** 4)), len(x))
def taruh(x, t, k):
    p = int(t * SR); a, b = max(p, 0), min(p + len(x), n)
    if b > a: J[a:b] += x[a - p:b - p] * k
def langkah(berat):
    t = np.arange(int(.16 * SR)) / SR; x = saring(R.normal(size=len(t)), 90 if berat else 260, 420 if berat else 1500) * np.exp(-t * (38 if berat else 60)) * np.clip(t / .003, 0, 1); x = x / np.abs(x).max(); return x + (.7 * np.sin(2 * np.pi * 78 * t) * np.exp(-t * 45) if berat else 0)
def desir(d):
    t = np.arange(int(d * SR)) / SR; q = t / d; x = R.normal(size=len(t)); a, b = saring(x, 250, 900), saring(x, 900, 3800); w = np.sin(np.pi * q) ** 2; y = (a * (1 - q) + b * q * 1.2) * w; return y / np.abs(y).max()
for putar, p0, akhir, berat, k in ((F.J.PUTAR, .29, F.BERHENTI, True, .11), (F.SI.PUTAR, .30, F.BERHENTI, False, .055)):
    for i in np.arange(-20, 1) / 2: t = akhir + (i - p0) * putar / 60; taruh(langkah(berat), t, k) if -.05 < t < akhir else None
    taruh(langkah(berat), akhir + F.HENTI * .85, k * .7)
for b, g in zip(F.BATAS, F.GAYA): d = .42 if g in ('kanan', 'kiri') else .55; taruh(desir(d), b - d * .55, .075 if g in ('kanan', 'kiri') else .055)
J += saring(R.normal(size=n), 60, 500) * .006                      # udara luar ruangan, hampir tidak terdengar
if sys.argv[2] != '-': v = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[2],'-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True, check=True).stdout, np.float32); J[:min(n, len(v))] += v[:n]
puncak = np.abs(J).max(); J *= min(1, .89 / puncak); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-c:a','pcm_s16le',sys.argv[3]], input=J.astype(np.float32).tobytes(), check=True); print('puncak', round(float(puncak), 3), 'panjang', round(n / SR, 2))
