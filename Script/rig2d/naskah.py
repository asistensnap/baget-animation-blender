"""Naskah + waktu bicara. Tanpa suara: waktu perkiraan.  python naskah.py <keluar.json>"""
import sys, json, numpy as np
NASKAH = [('Y1a','Y','Alin!',1.05),('Y1b','Y','Dari tadi senyum-senyum sendiri. Kamu kesurupan?',.42),('A1','A','Enggak, Bu Yati. Kata orang, senyum itu narik rezeki.',.45),('Y2','Y','Pantesan! Saya cemberut dua puluh tahun, yang ketarik cuma tukang tagih utang!',.42),('A2','A','Makanya, coba senyum dikit, Bu.',.55),('Y3','Y','Begini?',1.75),('A3a','A','Eh... udah, Bu. Cemberut lagi aja.',1.55),('A3b','A','Itu ayam tetangga pada pingsan.',.35)]
if __name__ == '__main__':
    t = 0; B = []; E = {'Y': [], 'A': []}
    for i, q, s, jeda in NASKAH:
        t += jeda; m = t; k = []; h = []
        for w in s.replace('-', ' ').split():
            a = t
            for c in w.lower():
                if c.isalpha(): h.append((c, round(t, 3), round(t + .068, 3))); t += .068
            k.append([w, round(a, 3), round(t, 3)]); t += .03 + (.22 if w[-1] in '.!?,' else 0)
        t = k[-1][2]; B.append(dict(id=i, siapa=q, mulai=m, akhir=t, kata=k, huruf=h))
    tot = t + 1.6; n = int(tot * 60) + 1
    for q in E: e = np.zeros(n); [e.__setitem__(slice(int(a * 60), int(z * 60) + 1), .2 if c in 'aiueo' else .1) for b in B if b['siapa'] == q for c, a, z in b['huruf']]; E[q] = e.tolist()
    json.dump(dict(fps=60, total=tot, baris=B, E=E, suara=''), open(sys.argv[1], 'w', encoding='utf-8')); print(round(tot, 2))
