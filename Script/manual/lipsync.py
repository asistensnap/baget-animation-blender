"""Waktu kata + suara -> gerak mulut otomatis (tidak melihat video asli).
python lipsync.py <waktu-kata.json> <video/suara> <keluar.json> [jumlah bingkai]
waktu-kata.json: {"akhir": detik, "kata": [["kata", mulai], ...]} atau hasil transkrip ElevenLabs {"words": [{"text","start","end"}, ...]}"""
import sys, json, subprocess, numpy as np
from elevenlabs import mulut, FPS
UCAP = dict(game='gém', enggak='énggak', nggak='nggak', handphone='henpon', online='onlain')   # kata yang dibaca beda dari tulisannya
VOKAL = 'aiueoé'   # é = e lebar seperti di 'game', e = e lemah seperti di 'kerja'
def ciri(sumber, detik):
    """Kekuatan suara tiap 10 ms di beberapa pita nada, sudah dinormalkan terhadap sekitarnya."""
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-t', str(detik), '-i', sumber, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(float) / 32768
    x = np.pad(x, 256); n = (len(x) - 512) // 160; F = np.abs(np.fft.rfft(x[np.arange(512)[None] + 160 * np.arange(n)[:, None]] * np.hanning(512), axis=1)) ** 2; hz = np.fft.rfftfreq(512, 1 / 16000)
    p = lambda a, b: 10 * np.log10(F[:, (hz >= a) & (hz < b)].sum(1) + 1e-7); hal = lambda v: np.convolve(np.pad(v, 1, 'edge'), [.25, .5, .25], 'valid')
    def lokal(v, w=60): k = np.exp(-np.arange(-w, w + 1) ** 2 / 2 / (w / 2.5) ** 2); s = np.convolve(np.ones(n), k, 'same'); m = np.convolve(v, k, 'same') / s; return np.clip((v - m) / max(np.sqrt(np.convolve((v - m) ** 2, k, 'same') / s).mean(), 1), -2, 2)
    total = hal(p(120, 6000)); inti = hal(p(450, 3000)); ada = np.clip((total - np.percentile(total, 98) + 26) / 8, 0, 1)
    return dict(sepi=total - np.percentile(total, 98), inti=lokal(inti), depan=lokal(hal(p(1700, 3200) - p(450, 1200))) * ada, buka=lokal(hal(p(600, 1300) - p(200, 480))) * ada, desis=lokal(hal(p(4000, 7800) - p(300, 3000))), dengung=lokal(hal(p(100, 600) - p(1300, 3800))) * ada, keras=lokal(total))
def nilai(c, f):
    i, k, d, b, s, g = (f[q] for q in ('inti', 'keras', 'depan', 'buka', 'desis', 'dengung')); r = (i + k) / 2
    if c == '_': return np.where(f['sepi'] < -28, .7, -2.5)
    if c in VOKAL: return dict(a=r + .6 * b, i=.7 * k + .9 * d - .3 * b, e=r + .4 * d, é=r + .4 * d, o=r - .5 * d + .2 * b, u=.7 * k - .5 * d - .4 * b)[c]
    if c in 'mnN': return -.6 * k + .8 * g - .3 * np.maximum(d, 0)   # dengung: nada atas hilang
    if c in 'scjz': return -.5 * r + .7 * s
    if c in 'lrwyh': return -.4 * r
    return -.9 * r
def eja(w):
    w = ''.join(c for c in w.lower() if c.isalpha()); return UCAP.get(w, w).replace('ngg', 'Ng').replace('ng', 'N').replace('ny', 'y').replace('kh', 'k').replace('sy', 's')
def semua(j, f):
    """Cocokkan semua huruf sekaligus. Awal kata dari ElevenLabs dipakai sebagai patokan yang boleh bergeser sedikit."""
    U = []
    for t, a in j['kata']: h = eja(t); U += [('_', None, 0)] + [(c, a if k == 0 else None, k == len(h) - 1) for k, c in enumerate(h)]
    U.append(('_', None, 0)); n = min(len(f['inti']), round(j['akhir'] * 100) + 15); V = np.full(n + 1, -1e9); V[0] = 0; P = []
    for c, a, akhir in U:
        if a is not None: q = np.arange(n + 1) - a * 100; V = np.where(np.abs(q) <= 12, V - (q / 5) ** 2, -1e9)
        C = np.r_[0, np.cumsum(nilai(c, f)[:n])]; B = np.full(n + 1, -1e9); Q = np.zeros(n + 1, int); mu, kt = (11, 2.5) if c in VOKAL else (6, 3.5)
        for d in range(0, n + 1) if c == '_' else range(5 if c in VOKAL else 3, 120):
            if d > n: break
            v = V[:n + 1 - d] + C[d:] - C[:n + 1 - d] - (0 if c == '_' else kt * (.35 if akhir and d > mu else 1) * np.log(d / mu) ** 2); k = v > B[d:]; B[d:][k] = v[k]; Q[d:][k] = d
        V = B; P.append(Q)
    e = n; o = []
    for (c, _, _), Q in zip(U[::-1], P[::-1]):
        d = Q[e]
        if c != '_': o.append(('n' if c == 'N' else c, (e - d) / 100, e / 100))
        e -= d
    return o[::-1]
def rapikan(j):
    if 'kata' in j: return j
    w = [x for x in j['words'] if x.get('type', 'word') == 'word' and any(c.isalpha() for c in x.get('text', x.get('word', '')))]; return dict(kata=[[x.get('text', x.get('word')), x['start']] for x in w], akhir=w[-1]['end'])
def volume(sumber, n):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-t', str(n / FPS + .1), '-i', sumber, '-vn', '-ac', '1', '-ar', '15000', '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16).astype(float) / 32768
    x = np.pad(x, (0, max(0, n * 500 + 500 - len(x)))); r = np.sqrt((x[:n * 500].reshape(n, 500) ** 2).mean(1)); return (r * .33 / max(np.percentile(r, 97), 1e-3)).round(4).tolist()
if __name__ == '__main__':
    import os; j = rapikan(json.load(open(sys.argv[1], encoding='utf-8'))); n = int(sys.argv[4]) if len(sys.argv) > 4 else int((j['akhir'] + .3) * FPS)
    H = semua(j, ciri(sys.argv[2], n / FPS + .1)); json.dump(dict(fps=FPS, n=n, suara=os.path.abspath(sys.argv[2]), huruf=H, seg=mulut(H, n), E=volume(sys.argv[2], n)), open(sys.argv[3], 'w')); print(' '.join(f'{c}{a:.2f}' for c, a, _ in H))
