"""Akting: waktu huruf (waktu.json) -> nilai tiap bingkai untuk tulang, wajah, mata, dan kamera. Tidak ada goyang terus-menerus: tokoh diam lalu bergerak seperlunya."""
import json, numpy as np
ss = lambda t: np.clip(t, 0, 1) ** 3 * (np.clip(t, 0, 1) * (np.clip(t, 0, 1) * 6 - 15) + 10)
def jalur(t, K):
    """K = [(waktu mulai pindah, lama pindah, nilai)]; di antaranya diam. Pindah = lengkung halus."""
    v = np.array(K[0][2], float) * np.ones_like(np.asarray(t, float)[..., None] if np.ndim(K[0][2]) else t)
    for a, d, w in K[1:]: u = ss((np.asarray(t, float) - a) / d); u = u[..., None] if np.ndim(w) else u; v = v + (np.array(w, float) - v) * u
    return v
# bentuk bibir tiap bunyi: rahang, atas, bawah, lebar, kerucut
BUNYI = dict(a=(.62,.22,.26,.10,0), e=(.34,.20,.24,.40,0), i=(.16,.24,.30,.62,0), o=(.42,.10,.14,0,.62), u=(.18,.06,.10,0,.92), m=(0,0,0,0,0), b=(0,0,0,0,0), p=(0,0,0,0,0), f=(.06,.24,0,.1,0), v=(.06,.24,0,.1,0), s=(.09,.26,.34,.42,0), z=(.09,.26,.34,.42,0), c=(.12,.24,.30,.18,.22), j=(.12,.24,.30,.18,.22), t=(.14,.18,.22,.22,0), d=(.15,.18,.22,.2,0), n=(.15,.16,.20,.2,0), l=(.20,.18,.22,.2,0), r=(.20,.18,.22,.14,.08), k=(.20,.16,.18,.14,0), g=(.20,.16,.18,.14,0), h=(.26,.14,.18,.12,0), y=(.14,.20,.26,.48,0), w=(.12,.06,.10,0,.8), q=(.2,.16,.18,.14,0), x=(.09,.26,.34,.42,0))
def bibir(t, huruf, tenaga=1.):
    """Bibir mendahului bunyi sedikit; bunyi rapat (m, b, p) wajib tertutup."""
    o = np.zeros((len(t), 5)); W = np.full(len(t), .55); rap = np.zeros(len(t)); T = t + .035
    for c, a, z in huruf:
        if c not in BUNYI: continue
        v = np.array(BUNYI[c]); vok = c in 'aiueo'; m = (a + z) / 2; r = max((z - a) * .85, .045) * (1.15 if vok else .85); g = np.exp(-((T - m) / r) ** 2) * (1.25 if vok else .9); o += g[:, None] * v * [tenaga, 1, 1, 1, 1]; W += g
        if c in 'mbp': rap = np.maximum(rap, np.exp(-((T - m) / max((z - a) * .62, .036)) ** 4))
    o = o / W[:, None] * (1 - .97 * rap[:, None]); k = np.array([.06, .22, .56, .22, .06]) if False else np.array([.2, .6, .2]); return np.stack([np.convolve(np.pad(q, 1, 'edge'), k, 'valid') for q in o.T], 1)
def kedip(t, T):
    b = np.zeros_like(t)
    for a in T: u = t - a; b = np.maximum(b, np.where(u < .075, ss(u / .075), 1 - ss((u - .115) / .16)) * (u > 0))
    return b
def buat(waktu, fps=24):
    D = json.load(open(waktu, encoding='utf-8')); n = int(D['total'] * fps); t = np.arange(n) / fps; B = {b['id']: b for b in D['baris']}; kata = lambda i, w: next(k for k in B[i]['kata'] if k[0].lower().startswith(w)); Y1, Y2, A1 = B['Y1a'], B['Y1b'], B['A1']; tk = kata('Y1b', 'kamu')[1]; O = {}; tY, tY2, tA = Y1['mulai'], Y2['mulai'], A1['mulai']; tb = kata('A1', 'bu')[1]; to = kata('A1', 'kata')[1]; ts = kata('A1', 'senyum')[1]; tr = kata('A1', 'rezeki')[1]; akhir = A1['akhir']; nap = lambda f, a: a * np.sin(2 * np.pi * t / f)
    hY, hA = [h for b in (Y1, Y2) for h in b['huruf']], A1['huruf']; LY, LA = bibir(t, hY, 1.08), bibir(t, hA, 1.0); bic = lambda b, p=.18: ss((t - b['mulai'] + p) / p) * (1 - ss((t - b['akhir']) / .3)); sY = np.maximum(bic(Y1), bic(Y2)); sA = bic(A1); nm = ('rahang', 'atas', 'bawah', 'lebar', 'kerucut')
    # ---------- Bu Yati: tangan kiri di pinggang, tangan satunya menunjuk; badan condong saat menegur ----------
    P = {}; j = lambda *K: jalur(t, K); V = lambda x=0, y=0, z=0: np.stack(np.broadcast_arrays(x * np.ones(n), y, z), 1)
    ang = j((0, 1, 0.), (tY - .22, .34, 1.), (Y1['akhir'] + .02, .4, .55), (tk - .2, .32, 1.), (Y2['akhir'] + .15, .6, .5)); tun = j((0, 1, 0.), (tY - .30, .42, 1.), (Y2['akhir'] + .30, .7, .55)); ket = sum(a * np.exp(-((t - w) / .085) ** 2) for w, a in ((tY + .10, 1), (kata('Y1b', 'tadi')[1] + .08, .7), (kata('Y1b', 'sendiri')[1] + .1, .8), (tk + .08, .8), (kata('Y1b', 'kesurupan')[1] + .22, 1.1)))
    P['Yati'] = dict(spine=V(1.5 + 4.0 * ang + nap(3.6, .25), 0, 1.5 * ang), chest=V(1. + 3.0 * ang + nap(3.6, .35), 0, 2.5 * ang), neck=V(3.5 * ang - 1.5 * ket), head=V(-3. - 1.5 * ang + 4.0 * ket + 2.0 * j((0, 1, 0.), (tk + .2, .4, 1.), (tA, .5, 0.)), j((0, 1, 0.), (tk + .05, .45, 6.), (tA + .6, .6, 2.)), j((0, 1, 6.), (tY - .4, .35, 13.), (tY2 + .3, .5, 10.), (tk - .1, .4, 13.))),
        shoulder_L=V(0, -4 * tun, 0), upper_arm_L=V(-8 - 12 * tun - 4 * ket, -8 - 8 * tun, -6 * tun), forearm_L=V(-14 - 82 * tun + 10 * ket, 0, -8 * tun), hand_L=V(-4 + 2 * tun + 7 * ket, 0, 0),
        upper_arm_R=V(12, 41, 0), forearm_R=V(-24, -92, 0), hand_R=V(0, -34, 28))
    q = tun[:, None]; P['Yati'].update({'jari1a_L': V(-6 * (1 - tun) - 4 * tun), 'jari1b_L': V(-10 * (1 - tun) - 4 * tun), 'jempola_L': V(-6, 0, -12 * tun), 'jempolb_L': V(-8 - 16 * tun)}); [P['Yati'].update({f'jari{i}a_L': V(0, 10 + (62 + 3 * i) * tun), f'jari{i}b_L': V(0, 14 + 74 * tun)}) for i in (2, 3, 4)]; P['Yati'].update({'jari1a_L': V(0, 7 + 2 * tun), 'jari1b_L': V(0, 10 - 4 * tun)}); [P['Yati'].update({f'jari{i}a_R': V(0, -12 - 3 * i), f'jari{i}b_R': V(0, -22)}) for i in (1, 2, 3, 4)]
    bn = kedip(t, [.45, tY2 + .02, tk - .12, tA + .35, to + .4]); W = dict(zip(nm, LY.T)); mk = ang; W.update(alis_marah=.35 + .65 * mk, alis_naik=j((0, 1, 0.), (tk + .05, .25, .55), (tA + .5, .5, .1)), cemberut=(.40 + .30 * mk) * (1 - .35 * sY), sipit=.12 + .16 * mk, besar=.5 * j((0, 1, 0.), (tY - .1, .18, 1.), (tY + .55, .4, .2), (tk, .2, 1.), (tA, .5, 0.)), kedip50=1 - np.abs(2 * bn - 1), kedip100=np.clip(2 * bn - 1, 0, 1)); O['wajah_Yati'] = W
    # ---------- Alin: melamun sambil senyum, menoleh kaget, lalu menjawab ceria ----------
    kg = np.exp(-((t - tY - .30) / .16) ** 2); toleh = j((0, 1, 0.), (tY + .12, .38, 1.)); gs = j((0, 1, 0.), (tA - .1, .45, 1.), (akhir + .1, .7, .35)); mir = j((0, 1, 0.), (tk + .3, .5, .5), (tA - .05, .45, 1.), (to - .1, .5, -.55), (ts - .05, .5, .8), (akhir, .7, .6)); kA = sum(a * np.exp(-((t - w) / .09) ** 2) for w, a in ((tA + .12, 1.), (tb + .3, .6), (ts + .18, .8), (tr + .3, 1.1)))
    P['Alin'] = dict(spine=V(-1. + 1.5 * gs - 1.6 * kg + nap(3.1, .25), -1.2 * mir), chest=V(-1.5 + 1.5 * gs - 1.8 * kg + nap(3.1, .35), 1.5 * mir), neck=V(2 - 3 * kg, 1.5 * mir), head=V(-1. + 3.5 * kA - 3 * kg + 5. * (1 - toleh), 5.5 * mir - 3. * (1 - toleh), -9 - 6 * toleh + 22 * (1 - toleh)),
        shoulder_L=V(0, -5 * kg - 3 * gs), shoulder_R=V(0, 5 * kg + 3 * gs))
    buka = j((0, 1, 0.), (tA + .0, .5, .55), (to - .12, .5, 1.), (tr + .35, .6, .35)); P['Alin'].update(upper_arm_R=V(-12 - 8 * buka, 9 + 6 * buka), forearm_R=V(-68 - 14 * buka - 5 * kA, 0, 44 - 34 * buka), hand_R=V(-4 - 8 * buka, 0, -60 * buka), upper_arm_L=V(-12 - 2 * gs, -9), forearm_L=V(-64 - 3 * gs, 0, -46), hand_L=V(-4, 0, 0))
    for sd, g in (('L', 1), ('R', -1)): [P['Alin'].update({f'jari{i}a_{sd}': V(0, g * (13 + 5 * i - (6 * buka if g < 0 else 0))), f'jari{i}b_{sd}': V(0, g * (18 + 3 * i - (8 * buka if g < 0 else 0)))}) for i in (1, 2, 3, 4)]; P['Alin'][f'jempolb_{sd}'] = V(-8)
    bn = kedip(t, [.30, tY + .10, tY2 + 1.1, tk + .75, tA - .08, to - .1, tr - .15, akhir + .35]); W = dict(zip(nm, LA.T)); sen = j((0, 1, .75), (tY + .1, .2, .25), (tY + .8, .5, .5), (tk + .1, .4, .3), (tA - .15, .35, .8), (to, .5, .6), (ts, .4, .95), (akhir, .5, 1.1)); W.update(senyum=sen * (1 - .35 * sA), atas=W['atas'] + .10 * sen * sA, alis_naik=.10 + .75 * kg + .55 * j((0, 1, 0.), (tk + .15, .35, .8), (tA, .4, .5), (to, .4, .2), (ts, .35, .9), (akhir, .5, .5)), alis_sedih=.42 + .25 * j((0, 1, 0.), (tk + .1, .4, 1.), (tA, .4, 0.)), sipit=.12 + .30 * j((0, 1, .7), (tY, .2, 0.), (ts + .1, .4, 1.)), besar=.7 * kg, kedip50=1 - np.abs(2 * bn - 1), kedip100=np.clip(2 * bn - 1, 0, 1)); O['wajah_Alin'] = W
    O['pose'] = P; O['pandang'] = dict(Yati=j((0, 1, 1.)), Alin=toleh); O['t'] = t; O['fps'] = fps; O['bicara'] = dict(Yati=sY, Alin=sA)
    # ---------- kamera: (mulai, akhir, letak awal -> akhir, sasaran, lensa awal -> akhir, tokoh fokus) ----------
    c1, c2 = tk - .26, tA - .20; O['kamera'] = [(0, c1, (.04, -3.65, 1.22), (.02, -3.40, 1.24), (0, 0, 1.05), (-.01, 0, 1.13), 73, 78, 'Yati'), (c1, c2, (.42, -1.42, 1.33), (.38, -1.32, 1.33), (-.285, 0, 1.235), (-.285, 0, 1.245), 75, 78, 'Yati'), (c2, 99, (-.36, -1.62, 1.47), (-.32, -1.44, 1.45), (.295, 0, 1.335), (.295, 0, 1.350), 86, 92, 'Alin')]; return O
