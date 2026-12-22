import sys, numpy as np, jalan as J; from dasar2d import tulis
S = 1.36; R = []
for f in range(0, 52, 7):
    C = np.empty((770, 400, 3), np.float32); C[:] = (128, 132, 138); C[744:] = (95, 95, 98); J.tempel(C, *J.karakter(f, S, lambda t: 185., 745., lambda f: 1. if f == 35 else 0.)); R.append(C)
tulis(np.concatenate([np.concatenate(R[:4], 1), np.concatenate(R[4:], 1)], 0), sys.argv[1])
# kaki yang menapak harus diam terhadap tanah: titik tumit / ujung di dunia
g = []
for p in np.linspace(.0, J.TAPAK, 63):
    x, y, a = J.tapak(p); X, Y = (J.HX, J.HY) if p < .32 else (J.UX, J.UY); c, s = np.cos(a), np.sin(a); g.append((p >= .32, x + c*(X-J.PX) - s*(Y-J.PY) + J.LAJU*p, y + s*(X-J.PX) + c*(Y-J.PY)))
g = np.array(g); print('geser telapak (px):', [round(float(np.ptp(g[g[:, 0] == k][:, i])), 4) for k in (0, 1) for i in (1, 2)])
q = np.array([J.kaki(p) for p in np.arange(0, 2, 1/400)]); v = np.diff(q, axis=0); print('lompatan kecepatan terbesar (px, px, rad per 1/400 putaran):', np.abs(np.diff(v, axis=0)).max(0).round(4)); 
low = []
for p in np.arange(0, 1, .01):
    x, y, a = J.kaki(p); c, s = np.cos(a), np.sin(a); low.append(max(y + s*(X-J.PX) + c*(Y-J.PY) for X, Y in ((53, 541), (90, 543.5), (141, 541.5))))
print('titik terendah sepatu maks', round(max(low), 1), 'tanah', J.J['tanah'])
