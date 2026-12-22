"""Suara tokoh + waktu kata -> satu jalur suara, waktu huruf untuk bibir, dan tenaga suara.
   python suara_short.py <keluar.wav> <keluar.json> Y=<suara.mp3>,<kata.json> A=<suara.mp3>,<kata.json>
   kata.json: {"words": [{"text","start","end"}, ...]} (hasil transkrip ElevenLabs)"""
import sys, json, re, subprocess, numpy as np; sys.path.insert(0, 'D:/Baget Animation Blender/Script/manual')
import lipsync as LS
from naskah import NASKAH
SR = 48000; bersih = lambda w: re.sub(r'[^a-z]', '', w.lower())
def baca(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'], capture_output=True, check=True).stdout, np.float32).copy()
def pasang(naskah, dengar):
    """Pasangkan kata naskah dengan kata yang terdengar (jarak sunting), keluar waktu tiap kata naskah."""
    from difflib import SequenceMatcher as SM; n, m = len(naskah), len(dengar); D = np.full((n + 1, m + 1), 1e9); D[0] = np.arange(m + 1) * .6; D[:, 0] = np.arange(n + 1) * .8; B = {}
    for i in range(1, n + 1):
        for j in range(1, m + 1): c = [(D[i-1, j-1] + 1 - SM(None, naskah[i-1], bersih(dengar[j-1]['text'])).ratio(), 0), (D[i-1, j] + .8, 1), (D[i, j-1] + .6, 2)]; D[i, j], B[i, j] = min(c)
    i, j = n, m; o = [None] * n
    while i and j:
        b = B[i, j]
        if b == 0: i -= 1; j -= 1; o[i] = (dengar[j]['start'], dengar[j]['end'])
        elif b == 1: i -= 1
        else: j -= 1
    return o
if __name__ == '__main__':
    src = {a[0]: a[2:].split(',') for a in sys.argv[3:]}; X = {q: baca(v[0]) for q, v in src.items()}; CR = {q: LS.ciri(v[0], len(X[q]) / SR) for q, v in src.items()}; WK = {}
    for q, v in src.items():
        ws = [w for w in json.load(open(v[1], encoding='utf-8'))['words'] if w.get('type', 'word') == 'word' and bersih(w['text'])]; d = []
        for w in ws:                                        # "senyum-senyum" -> dua kata
            p = [x for x in re.split(r'[-\s]+', w['text']) if bersih(x)]; n = sum(len(x) for x in p); a = w['start']
            for x in p: z = a + (w['end'] - w['start']) * len(x) / n; d.append(dict(text=x, start=a, end=z)); a = z
        nk = [(i, w) for i, s, t, _ in NASKAH if s == q for w in t.replace('-', ' ').split()]; WK[q] = [(i, w, t) for (i, w), t in zip(nk, pasang([bersih(w) for _, w in nk], d))]
    t = 0.; B = []; jalur = np.zeros(int(60 * SR), np.float32); SQ = {'Y': np.zeros(int(60 * SR), np.float32), 'A': np.zeros(int(60 * SR), np.float32)}
    for i, q, s, jeda in NASKAH:
        k = [(w, z) for j, w, z in WK[q] if j == i]; ada = [z for _, z in k if z]; a, z = ada[0][0], ada[-1][1]; x = X[q]; r = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same')); amb = max(np.percentile(r, 97) * .035, 1e-4); sbl = [y[1] for j, w, y in WK[q] if y and y[1] <= a + .001]; ssd = [y[0] for j, w, y in WK[q] if y and y[0] >= z - .001]; a0 = max(a - .16, sbl[-1] if sbl else 0); z0 = min(z + .40, ssd[0] if ssd else len(x) / SR); ia, iz = int(a0 * SR), int(z0 * SR); hid = np.nonzero(r[ia:iz] > amb)[0]; a1 = ia + max(hid[0] - int(.02 * SR), 0); z1 = ia + min(hid[-1] + int(.05 * SR), iz - ia); seg = x[a1:z1].copy(); n = min(int(.012 * SR), len(seg) // 4); seg[:n] *= np.linspace(0, 1, n); seg[-n:] *= np.linspace(1, 0, n)
        d = len(seg) / SR; kt = [[w, (y[0] - a1 / SR) if y else None] for w, y in k]
        for j, (w, y) in enumerate(kt):
            if y is None: kt[j][1] = kt[j - 1][1] + .25 if j else .02
            kt[j][1] = max(kt[j][1], .02)
        H = LS.semua(dict(kata=kt, akhir=d), {n: v[round(a1 / SR * 100):round(a1 / SR * 100) + round(d * 100)] for n, v in CR[q].items()}); t += jeda; p = int(t * SR); jalur[p:p + len(seg)] += seg; SQ[q][p:p + len(seg)] += seg; hf = [[c, round(t + u, 3), round(t + v, 3)] for c, u, v in H]; ka = []; o = 0
        for w, y in kt: n = len(LS.eja(w)); g = hf[o:o + n]; o += n; ka.append([w, g[0][1] if g else t + y, g[-1][2] if g else t + y + .1])
        B.append(dict(id=i, siapa=q, mulai=t, akhir=t + d, kata=ka, huruf=hf)); print(i, round(t, 2), round(t + d, 2), ' '.join(f'{w}@{u:.2f}' for w, u, _ in ka)); t += d
    tot = t + 1.7; n = int(tot * SR); mix = jalur[:n]; mix *= .82 / max(np.abs(mix).max(), 1e-6); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','1','-ar',str(SR),'-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=9','-ar',str(SR),sys.argv[1]], input=mix.tobytes(), check=True); h = SR // 60; E = {q: np.sqrt((v[:n // h * h].reshape(-1, h) ** 2).mean(1)).round(4).tolist() for q, v in SQ.items()}
    json.dump(dict(fps=60, total=tot, baris=B, E=E, suara=sys.argv[1]), open(sys.argv[2], 'w', encoding='utf-8')); print('total', round(tot, 2))
