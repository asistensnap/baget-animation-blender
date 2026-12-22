"""Suara suasana gang siang (dibuat sendiri): udara pelan, burung, desir baju saat menunjuk; digabung dengan suara tokoh bila ada.
   python suasana.py waktu.json <suara.wav|-> keluar.wav"""
import sys, json, subprocess, numpy as np
SR = 48000; W = json.load(open(sys.argv[1], encoding='utf-8')); n = int(W['total'] * SR); R = np.random.default_rng(11); J = np.zeros((n, 2)); B = {b['id']: b for b in W['baris']}
def saring(x, a, b): f = np.fft.rfft(x); hz = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f / (1 + (a / np.maximum(hz, 1)) ** 4) / (1 + (hz / b) ** 4), len(x))
def taruh(x, t, k, kiri=.5):
    p = int(t * SR); a, b = max(p, 0), min(p + len(x), n)
    if b > a: J[a:b] += x[a - p:b - p, None] * k * np.sqrt([kiri, 1 - kiri])
u = saring(R.normal(size=n), 70, 420); J += (u / np.abs(u).max() * .035)[:, None]
def cuit(f0, f1, d): t = np.arange(int(d * SR)) / SR; q = t / d; f = f0 + (f1 - f0) * q + 260 * np.sin(2 * np.pi * 28 * t); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * q) ** 1.5
for t0, f, kr in ((.25, 3300, .25), (2.7, 4100, .8), (5.15, 3500, .3), (8.95, 3900, .7)):
    for i in range(3): taruh(cuit(f + 160 * i, f + 700 - 250 * i, .085), t0 + i * .13, .022, kr)
def desir(d): t = np.arange(int(d * SR)) / SR; x = saring(R.normal(size=len(t)), 500, 2600) * np.sin(np.pi * t / d) ** 2; return x / np.abs(x).max()
taruh(desir(.34), B['Y1a']['mulai'] - .3, .05, .65); taruh(desir(.40), B['A1']['mulai'], .03, .4); J *= np.clip(np.minimum(np.arange(n), n - np.arange(n)) / (.25 * SR), 0, 1)[:, None]
if sys.argv[2] != '-': v = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[2],'-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True, check=True).stdout, np.float32); m = min(n, len(v)); J[:m] += v[:m, None]
J *= min(1, .89 / np.abs(J).max()); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-c:a','pcm_s16le',sys.argv[3]], input=J.astype(np.float32).tobytes(), check=True); print('suasana', round(n / SR, 2))
