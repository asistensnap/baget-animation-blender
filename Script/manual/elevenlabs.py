"""Ambil waktu tiap huruf dari ElevenLabs, lalu ubah jadi gerak mulut Bu Yati.
python elevenlabs.py <video/suara> <keluar.json> [detik]
Kuncinya dibaca dari file terkunci milik akun Windows ini (~/.elevenlabs-key), tidak pernah ditampilkan."""
import sys, os, json, ctypes, subprocess, uuid, urllib.request, urllib.error
from ctypes import wintypes
FPS = 30
class Gumpal(ctypes.Structure): _fields_ = [('n', wintypes.DWORD), ('p', ctypes.POINTER(ctypes.c_char))]
def kunci(p=os.path.expanduser('~/.elevenlabs-key')):
    if not os.path.exists(p): sys.exit('Kunci ElevenLabs belum disimpan.')
    b = bytes.fromhex(open(p, encoding='utf-8-sig').read().strip()); i = Gumpal(len(b), ctypes.cast(ctypes.create_string_buffer(b, len(b)), ctypes.POINTER(ctypes.c_char))); o = Gumpal()
    if not ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(i), None, None, None, None, 0, ctypes.byref(o)): sys.exit('Kunci tidak bisa dibuka. Simpan ulang dari akun Windows ini.')
    return ctypes.string_at(o.p, o.n).decode('utf-16-le').strip()
def dengar(sumber, detik):
    a = subprocess.run(['ffmpeg', '-v', 'error', '-t', str(detik), '-i', sumber, '-vn', '-ac', '1', '-ar', '16000', '-f', 'wav', '-'], capture_output=True, check=True).stdout; m = uuid.uuid4().hex; isi = b''
    for k, v in dict(model_id='scribe_v3', language_code='id', timestamps_granularity='character', tag_audio_events='false').items(): isi += f'--{m}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    isi += f'--{m}\r\nContent-Disposition: form-data; name="file"; filename="suara.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode() + a + f'\r\n--{m}--\r\n'.encode()
    try: return json.load(urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io/v1/speech-to-text', isi, {'xi-api-key': kunci(), 'Content-Type': 'multipart/form-data; boundary=' + m}), timeout=60))
    except urllib.error.HTTPError as e: sys.exit(f'ElevenLabs menolak ({e.code}): {e.read().decode()[:300]}')
def huruf(j):
    """[(huruf, mulai, selesai)]; bila waktu huruf tidak ada, waktu kata dibagi rata."""
    o = []
    for w in j['words']:
        if w.get('type', 'word') != 'word': continue
        c = [(x['text'].lower(), x['start'], x['end']) for x in (w.get('characters') or []) if x.get('start') is not None] or [(t, w['start'] + (w['end'] - w['start']) * k / len(w['text']), w['start'] + (w['end'] - w['start']) * (k + 1) / len(w['text'])) for k, t in enumerate(w['text'].lower())]
        o += [x for x in c if x[0].isalpha()]
    return o
VOKAL = dict(a=('A', .85), i=('I', .8), u=('U', .9), o=('O', .85), e=('R', .85), é=('E', .75)); SEMI = dict(w=('U', .6), y=('I', .5), f=('I', .3), v=('I', .3), s=('I', .5), z=('I', .5), c=('I', .5), j=('I', .5))
def mulut(H, n, maju=.07):
    """Mulut mendahului suara sedikit, m/b/p selalu menutup, konsonan lain mengikuti vokal sesudahnya."""
    F = [('tutup', 1.0)] * n; keras = lambda i: 0 <= i < n
    for k, (c, a, b) in enumerate(H):
        v = VOKAL.get(c) or SEMI.get(c)
        if c in 'mbp': v = ('tutup', 1.0)
        elif not v:
            q = next((VOKAL[x[0]] for x in H[k + 1:k + 3] if x[0] in VOKAL and x[1] - b < .15), None) or next((VOKAL[x[0]] for x in H[max(0, k - 2):k][::-1] if x[0] in VOKAL), ('R', .5)); v = (q[0], round(q[1] * .6, 2))
        if v[0] != 'tutup' and c in VOKAL: v = (v[0], round(v[1] * min(1.15, .62 + (b - a) * 2.6), 2))   # vokal pendek tidak sempat terbuka penuh
        i0 = round((a - maju) * FPS); i1 = max(round((b - maju) * FPS), i0 + (2 if v[0] == 'tutup' or c in VOKAL else 1))
        if k + 1 < len(H) and 0 < H[k + 1][1] - b < .12: i1 = max(i1, round((H[k + 1][1] - maju) * FPS))
        if c in 'mbp': i0 = min(i0, round((b - maju) * FPS) - 3)
        if c in 'mbp' and i1 - i0 > 5:   # bibir menutup paling lama 5 bingkai
            for i in filter(keras, range(i0, i1 - 5)): F[i] = F[i - 1]
            i0 = i1 - 5
        for i in filter(keras, range(i0, i1)): F[i] = v
    S = []
    for i, v in enumerate(F):
        if S and (S[-1][0], S[-1][3]) == v: S[-1][2] = i + 1
        else: S.append([v[0], i, i + 1, v[1]])
    k = 1
    while k < len(S):   # satu bingkai saja terlalu cepat untuk dilihat, kecuali bibir menutup
        if S[k][2] - S[k][1] < 2 and S[k][0] != 'tutup': S[k - 1][2] = S[k][2]; S.pop(k)
        else: k += 1
    return S
if __name__ == '__main__':
    d = float(sys.argv[3]) if len(sys.argv) > 3 else 60; j = dengar(sys.argv[1], d); H = huruf(j); n = int(d * FPS); json.dump(dict(fps=FPS, n=n, teks=j['text'], huruf=H, seg=mulut(H, n)), open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False); print('Terdengar:', j['text']); print(len(H), 'huruf')
