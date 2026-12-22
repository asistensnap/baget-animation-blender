# Suara -> urutan bentuk mulut (vokal dari formant, tutup dari jeda dan Rhubarb)
import sys, json, wave, numpy as np
SP = __import__('os').path.expanduser('~/AppData/Local/Temp/claude/s/376918098696/scratchpad/uji5/'); FPS, DUR = 30, 6.95
w = wave.open(SP + 's10k.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; sr = 10000
N = int(DUR * FPS); win = 300; ham = np.hamming(win)
def lpc(x, p=11):
    r = np.correlate(x, x, 'full')[len(x) - 1:len(x) + p]; R = r[np.abs(np.subtract.outer(np.arange(p), np.arange(p)))] + np.eye(p) * r[0] * 1e-4
    return np.r_[1, -np.linalg.solve(R, r[1:p + 1])]
def formant(x):
    x = np.append(x[0], x[1:] - 0.95 * x[:-1]) * ham; z = np.roots(lpc(x)); z = z[z.imag > 0.01]; f = np.angle(z) * sr / 2 / np.pi; b = -np.log(np.abs(z)) * sr / np.pi
    f = np.sort(f[(f > 220) & (f < 3600) & (b < 500)]); return (f[0], f[1]) if len(f) > 1 else (np.nan, np.nan)
E, F1, F2 = np.zeros(N), np.full(N, np.nan), np.full(N, np.nan)
for i in range(N):
    q = []; e = []
    for d in (-0.012, 0, 0.012):
        s = int((i / FPS + d) * sr); x = a[max(s, 0):max(s, 0) + win]
        if len(x) < win: x = np.pad(x, (0, win - len(x)))
        e.append(np.sqrt((x ** 2).mean())); q.append(formant(x) if e[-1] > 0.02 else (np.nan, np.nan))
    E[i] = max(e)
    q = np.array(q)
    if np.isfinite(q[:, 0]).any(): F1[i], F2[i] = np.nanmedian(q, 0)
pusat = dict(a=(820, 1450), i=(350, 2450), u=(390, 900), e=(560, 2050), o=(560, 1000), x=(520, 1500))
lokal = np.array([E[max(0, i - 4):i + 5].max() for i in range(N)]); rh = json.load(open(SP + 'mulut.json'))['mouthCues']
raw = []
for i in range(N):
    t = i / FPS
    if E[i] < 0.04 or E[i] < 0.25 * lokal[i] or any(c['value'] in 'AX' and c['start'] <= t < c['end'] and E[i] < 0.38 * lokal[i] for c in rh): raw.append('tutup'); continue
    if not np.isfinite(F1[i]) or F1[i] > 1150:   # teriak: vokal tak terbaca, ikuti naik-turun suara
        q = E[i] / E[max(0, i - 5):i + 6].mean(); raw.append(('A' if q > 1.06 else 'E' if q > .97 else 'R') if E[i] > .16 else 'R'); continue
    v = min(pusat, key=lambda k: abs(np.log(F1[i] / pusat[k][0])) + 1.2 * abs(np.log(F2[i] / pusat[k][1]))); keras = E[i] > 0.16
    raw.append({'a': 'A' if keras else 'R', 'e': 'E' if keras else 'I', 'i': 'I', 'o': 'O' if keras else 'U', 'u': 'U', 'x': 'R'}[v])
s = list(raw)
for _ in range(2): s = [max(set(s[max(0, i - 1):i + 2]), key=s[max(0, i - 1):i + 2].count) if s[max(0, i - 1):i + 2].count(s[i]) < 2 else s[i] for i in range(N)]
seg = []
for i, v in enumerate(s):
    if seg and seg[-1][0] == v: seg[-1][2] = i + 1
    else: seg.append([v, i, i + 1])
while True:   # buang yang terlalu pendek supaya mulut tidak bergetar
    j = [k for k, g in enumerate(seg) if g[2] - g[1] < (2 if g[0] == 'tutup' else 3)]
    if not j or len(seg) == 1: break
    k = min(j, key=lambda k: seg[k][2] - seg[k][1]); n = k - 1 if k and (k == len(seg) - 1 or seg[k - 1][2] - seg[k - 1][1] >= seg[k + 1][2] - seg[k + 1][1]) else k + 1
    seg[n][1], seg[n][2] = min(seg[n][1], seg[k][1]), max(seg[n][2], seg[k][2]); seg.pop(k); k = 1
    while k < len(seg):
        if seg[k][0] == seg[k - 1][0]: seg[k - 1][2] = seg[k][2]; seg.pop(k)
        else: k += 1
json.dump(dict(fps=FPS, n=N, seg=seg, E=E.tolist()), open(SP + 'gerak.json', 'w')); print(len(seg), 'bentuk;', ' '.join(f'{v}@{b / FPS:.2f}' for v, b, _ in seg))
