"""Badan, kebaya, rok, tangan, dan kaki Bu Yati."""
import bpy, numpy as np
from pahat import Medan, ss, kurva, smin, smax
from rakit import *
def cermin(L): return [q for n, p, a, b in L for q in ((n + '_L', p.replace('*', '_L'), a, b), (n + '_R', p.replace('*', '_R'), (-a[0], *a[1:]), (-b[0], *b[1:])))]
JARI = [('jari1', 185, 39, 46, 7.6), ('jari2', 187, 27, 50, 7.8), ('jari3', 187, 15, 46, 7.4), ('jari4', 185, 4, 37, 6.6)]          # nama, x, z, panjang, jari-jari
YT = -462.
def tulang_tangan(yt=YT, J=JARI, jp=((178, -424, 36), (171, -447, 52), (169, -468, 57))): return [q for n, x, z, p, r in J for q in ((n + 'a', 'hand*', (x, yt, z), (x - 2, yt - p * .48, z + 1)), (n + 'b', n + 'a*', (x - 2, yt - p * .48, z + 1), (x - 7, yt - p, z + 2)))] + [('jempola', 'hand*', jp[0], jp[1]), ('jempolb', 'jempola*', jp[1], jp[2])]
TULANG = [('root', None, (0, -837, 0), (0, -837, 60)), ('hips', 'root', (0, -430, -5), (0, -340, -5)), ('spine', 'hips', (0, -340, -5), (0, -250, -5)), ('chest', 'spine', (0, -250, -5), (0, -128, -15)), ('neck', 'chest', (0, -128, -15), (0, -72, -8)), ('head', 'neck', (0, -72, -8), (0, 60, -8))] + cermin([('shoulder', 'chest', (40, -132, -18), (132, -140, -16)), ('upper_arm', 'shoulder*', (132, -140, -16), (178, -285, -8)), ('forearm', 'upper_arm*', (178, -285, -8), (186, -412, 14)), ('hand', 'forearm*', (186, -412, 14), (186, -462, 21)), *tulang_tangan(), ('thigh', 'hips', (70, -440, -5), (76, -610, 2)), ('shin', 'thigh*', (76, -610, 2), (78, -790, -20)), ('foot', 'shin*', (78, -790, -20), (82, -826, 50))])
BADAN = [[-104,70,42,-70],[-112,92,54,-80],[-125,117,72,-98],[-150,128,102,-118],[-190,125,127,-126],[-230,122,126,-122],[-270,118,118,-112],[-287,117,116,-110],[-310,126,132,-120],[-360,146,152,-142],[-420,156,156,-153],[-500,159,154,-157]]
def kain_bunga(N=1536, L=300., bibit=3):
    """Kain hijau berbunga yang bisa disambung ke segala arah; 1 ubin = L u."""
    import os; f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tekstur', f'kain_bunga_{N}_{bibit}.png')
    if os.path.exists(f): im = bpy.data.images.load(f); im.name = 'Kain_bunga'; im.pack(); return im
    G = np.random.default_rng(bibit); y, x = np.mgrid[0:N, 0:N].astype(np.float32) * (L / N); C = np.empty((N, N, 3), np.float32); C[:] = (118, 122, 68); q = 2 * np.pi / L; C += (7 * np.sin(3 * q * x + 2 * np.sin(2 * q * y)) * np.sin(2 * q * y + 1.3 * np.sin(q * x)))[..., None]; titik = []
    def dekat(px, py, r): return all(np.hypot((px - a + L / 2) % L - L / 2, (py - b + L / 2) % L - L / 2) > r + c for a, b, c in titik)
    def bunga(R, w1, w2, tengah, n, jarak):
        k = 0
        for _ in range(6000):
            if k >= n: break
            px, py = G.uniform(0, L, 2)
            if not dekat(px, py, R + jarak): continue
            titik.append((px, py, R)); k += 1; dx, dy = (x - px + L / 2) % L - L / 2, (y - py + L / 2) % L - L / 2; r = np.hypot(dx, dy); a = np.arctan2(dy, dx) + G.uniform(0, 6.3); u = np.abs(np.cos(2.5 * a)); tepi = R * (.42 + .58 * u ** .55 - .10 * np.exp(-((1 - u) / .02) ** 2) * 0 - .09 * np.exp(-((1 - np.abs(np.cos(2.5 * a))) / .012))) * (1 + .05 * np.sin(5 * a + k)); m = np.clip((tepi - r) / (R * .05), 0, 1)[..., None]; t = np.clip(r / R, 0, 1)[..., None]; W = np.array(w1) * (1 - t) + np.array(w2) * t; urat = np.exp(-((np.abs(np.sin(2.5 * a)) * r / R) / .07) ** 2) * np.clip(1 - r / R / .72, 0, 1); W = W + (np.array(tengah) - W) * (urat * .75)[..., None]; W = W - 16 * (np.exp(-((1 - u) * 0 + (u / .28)) ** 2))[..., None]; W = W + (np.array(tengah) * .9 - W) * np.exp(-(r / (R * .15)) ** 2)[..., None]; C[:] = C * (1 - m) + W * m
    bunga(29, (232, 160, 116), (242, 196, 160), (214, 118, 48), 9, 6); bunga(19, (232, 160, 116), (242, 196, 160), (214, 118, 48), 7, 4); bunga(9.5, (222, 130, 40), (232, 156, 66), (170, 84, 24), 15, 3); C *= (1 + .045 * np.sin(x * 2 * np.pi / L * 210) * np.sin(y * 2 * np.pi / L * 210) + G.normal(0, .02, x.shape))[..., None]
    im = bpy.data.images.new('Kain_bunga', N, N); P = np.ones((N, N, 4), np.float32); P[..., :3] = np.clip(C, 0, 255) / 255; im.pixels.foreach_set(P.ravel()); im.update(); os.makedirs(os.path.dirname(f), exist_ok=True); im.filepath_raw = f; im.file_format = 'PNG'; im.save(); im.pack(); return im
def bahan_kain(nama, gambar, L, kasar=.85, bump=.25, warna2=None):
    m = bahan(nama, kasar=kasar, sheen=.25, spek=.25); N, K = m.node_tree.nodes, m.node_tree.links; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'asal'; uvn = N.new('ShaderNodeUVMap'); uvn.uv_map = 'UV'; t = N.new('ShaderNodeTexImage'); t.image = gambar; K.new(uvn.outputs[0], t.inputs[0]); w = N.new('ShaderNodeAttribute'); w.attribute_name = 'warna'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; K.new(w.outputs['Alpha'] if False else w.outputs['Color'], mx.inputs[7]); K.new(t.outputs[0], mx.inputs[6]); f = N.new('ShaderNodeAttribute'); f.attribute_name = 'pelisir'; K.new(f.outputs['Fac'], mx.inputs[0]); K.new(mx.outputs[2], N['Principled BSDF'].inputs['Base Color'])
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 4.5; n1.inputs['Detail'].default_value = 2; n1.inputs['Distortion'].default_value = .8; K.new(a.outputs['Vector'], n1.inputs['Vector']); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .012; K.new(n1.outputs[0], b.inputs['Height']); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 90; K.new(a.outputs['Vector'], n2.inputs['Vector']); b2 = N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .25; b2.inputs['Distance'].default_value = .001; K.new(n2.outputs[0], b2.inputs['Height']); K.new(b.outputs[0], b2.inputs['Normal']); K.new(b2.outputs[0], N['Principled BSDF'].inputs['Normal']); return m
def atribut(o, nama, v): a = o.data.attributes.new(nama, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32))
def badan_tulang(y): c = ss((y + 285) / 60); h = ss((-320 - y) / 60); return dict(chest=c, spine=(1 - c) * (1 - h), hips=(1 - c) * h)
def leher_v(ax, z): return np.where(z > -12, np.interp(ax, [0, 14, 34, 54, 68, 76], [-176, -164, -143, -118, -92, -76]), np.interp(ax, [0, 60, 78], [-92, -90, -74]))
def lengan(M, k=7.):
    for g in (1, -1): M.rantai([(g * 128, -150, -16), (g * 152, -200, -13), (g * 178, -285, -8), (g * 183, -330, 0), (g * 186, -400, 12), (g * 186, -418, 15)], [36, 35, 30.5, 31, 21, 20], k)
PERG = np.array([186, -412, 14.])
def ke_tangan(P, perg, f): return (np.asarray(P, float) - PERG) * f + np.asarray(perg, float)
def tangan(M, perg=PERG, f=1., kurus=1.):
    for g in (1, -1):
        T = lambda *P: ke_tangan(P, perg, f) * [g, 1, 1]; r_ = f * kurus
        M.bola(T((186, -441, 21))[0], np.array((13.5 * kurus, 28, 23 * (.35 + .65 * kurus))) * f, 9 * f); M.bola(T((181, -428, 33))[0], np.array((11, 17, 14)) * r_, 6 * f)
        for n, x, z, p, r in JARI: M.rantai(T((x, YT + 6, z), (x - 2, YT - p * .48, z + 1), (x - 7, YT - p + r, z + 2)), np.array([r * 1.05, r * .98, r * .88]) * r_, 2.2 * f)
        M.rantai(T((180, -426, 35), (171, -447, 52), (169, -462, 56.5)), np.array([10, 9, 7.6]) * r_, 3.5 * f)
def bobot_lengan(V, yt=YT, J=JARI, siku=-285, gelang=-412, jp=(-424, -447)):
    x, y, z = V.T; W = {}; g = x > 0; f = ss((siku + 17 - y) / 34); h = ss((gelang + 11 - y) / 22); zj = np.array([q[2] for q in J]); idx = np.argmin(np.abs(z[:, None] - zj), 1); pj = np.array([q[3] for q in J])[idx]; jp0 = ss((z - 41 + (y - jp[0]) * .28) / 7) * ss((jp[0] + 4 - y) / 12) * (y > yt - 14); jp1 = ss((jp[1] + 5 - y) / 10) * jp0; ja = ss((yt + 6 - y) / 12) * (1 - (jp0 > .3)); jb = ss((yt - pj * .48 + 5 - y) / 10) * ja; tg = h * (1 - np.maximum(jp0, ja))
    for sd, m in (('L', g), ('R', ~g)):
        W[f'upper_arm_{sd}'] = (1 - f) * m; W[f'forearm_{sd}'] = f * (1 - h) * m; W[f'hand_{sd}'] = tg * m; W[f'jempola_{sd}'] = h * (jp0 - jp1) * m; W[f'jempolb_{sd}'] = h * jp1 * m
        for i, q in enumerate(J): W[f'{q[0]}a_{sd}'] = h * (ja - jb) * (idx == i) * m; W[f'{q[0]}b_{sd}'] = h * jb * (idx == i) * m
    return W
def badan(rk, K, S):
    kulit = bpy.data.materials['Kulit_Yati']; M = Medan((-222, -530, -62), (222, -108, 80), 1.6); lengan(M); tangan(M); V, Q = M.mesh(); x, y, z = V.T; t = ss((-395 - y) / 30); C = srgb((222, 138, 88)) * (1 - .0 * t)[:, None]; r = .5 * ss((-500 - y) / 10) + .35 * np.exp(-((y - YT) / 7) ** 2) * ss((np.abs(x) - 188) / 6); C = C + (srgb((214, 104, 76)) - C) * np.clip(r, 0, 1)[:, None]; jala('Lengan_Yati', V, Q, S, kulit, C, None, bobot_lengan(V), rk)
    # kebaya
    M = Medan((-226, -512, -172), (226, -88, 172), 1.7); M.loft(BADAN, n=2.25, zc=0., k=1)
    for g in (1, -1):
        d = np.array([.31, -.95, .05]); d /= np.linalg.norm(d); e = np.array([172, -250, -11.]); P = [(112, -146, -18), (138, -168, -17), (158, -206, -14), (177, -266, -10)]; R = [42, 45, 42, 40]
        def f(x, y, z):
            X = x * g; o = 1e3
            for (a, b, ra, rb) in zip(P, P[1:], R, R[1:]): a, b = np.array(a, float), np.array(b, float); u = b - a; t = np.clip(((X - a[0]) * u[0] + (y - a[1]) * u[1] + (z - a[2]) * u[2]) / (u @ u), 0, 1); o = np.minimum(o, np.sqrt((X - a[0] - t * u[0]) ** 2 + (y - a[1] - t * u[1]) ** 2 + (z - a[2] - t * u[2]) ** 2) - ra - (rb - ra) * t)
            pj = (X - e[0]) * d[0] + (y - e[1]) * d[1] + (z - e[2]) * d[2]; q = np.arctan2(z - e[2], X - e[0] - pj * d[0]); return smax(o, pj - 3.2 * np.abs(np.sin(q * 6.5)), 2.5)
        M.pakai(f, [min(g * 66, g * 226), -310, -66], [max(g * 66, g * 226), -96, 44], 15)
    M.pakai(lambda x, y, z: np.maximum(np.maximum(leher_v(np.abs(x), z) - y, np.abs(x) - 84), -80 - z).astype(np.float32), [-84, -180, -80], [84, -80, 172], 2., '-')
    M.pakai(lambda x, y, z: y + 494 + 4.2 * np.abs(np.sin(np.arctan2(x, z) * 19)) + 0 * z, [-226, -530, -172], [226, -486, 172], 1.5, '-'); M.pakai(lambda x, y, z: np.maximum(np.abs(x) - (-452 - y) * .16, y + 452), [-9, -512, 100], [9, -450, 172], 2, '-')
    for g in (1, -1):                                             # lipatan kain di ketiak, bawah dada, dan pinggang
        for P, r in (([(118, -176, 62), (96, -186, 98), (66, -200, 122)], 3), ([(122, -196, -40), (124, -226, 10), (112, -238, 60)], 3), ([(116, -262, 40), (96, -270, 82), (60, -274, 110)], 2.6), ([(122, -302, 30), (104, -312, 86), (70, -318, 122)], 2.6), ([(120, -300, -60), (92, -308, -100)], 2.6)): P = np.array(P, float) * [g, 1, 1]; tt = np.linspace(0, 1, 14); q = np.stack([np.interp(tt, np.linspace(0, 1, len(P)), P[:, i]) for i in range(3)], 1); q = M.tempel(q, r * .55); M.rantai(q, r, 9, '-')
    M.rantai([(0, y, float(M.depan(0, y)) + .9) for y in np.linspace(-180, -448, 24)], 1.3, 2, '-'); tepi = []
    for g in (1, -1): a = np.linspace(0, 74, 40); tepi += [np.stack([g * a, leher_v(a, np.full(40, 50.)) - 2.5, 0 * a], 1)]
    V, Q = M.mesh(); x, y, z = V.T; ax = np.abs(x); lv = leher_v(ax, z); pel = ss((8.5 + 2 * np.abs(np.sin(ax * .33)) - (lv - y)) / 1.5) * (ax < 84) * (y > -190) * (z > -82); w = ss((ax - (102 + 24 * ss((-150 - y) / 60))) / 28) * ss((y + 300) / 26); W = {k: v * (1 - w) for k, v in badan_tulang(y).items()}; sh = w * ss((y + 160) / 30) * .45
    for sd, m in (('L', x > 0), ('R', x <= 0)): W[f'upper_arm_{sd}'] = (w - sh) * m; W[f'shoulder_{sd}'] = sh * m
    kn = bahan_kain('Kebaya', kain_bunga(), 300.); o = jala('Kebaya', V, Q, S, kn, np.tile(srgb((112, 106, 62)), (len(V), 1)), None, W, rk, uv_baju(V, Q, 300., 3, lambda y: np.where(y > -302, 110 + 22 * ss((-150 - y) / 60), 999), ((130, -160, -16), (.31, -.95, .05)))); atribut(o, 'pelisir', pel * .85)
    # sabuk, rok, kancing
    def pita(nama, T, mat, n=160, putar=True, bob=None):
        T = np.array(T, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); P = []
        for yy, off in T: hw, zf, zb = kurva(BADAN, yy); s, c = np.sin(a), np.cos(a); e = 2 / 2.25; P.append(np.stack([np.sign(s) * np.abs(s) ** e * (hw + off), np.full(n, yy), np.where(c > 0, zf + off, -zb + off) * np.sign(c) * np.abs(c) ** e], 1))
        P = np.concatenate(P); i, j = np.arange(len(T) - 1)[:, None] * n, np.arange(n)[None]; q = np.stack([i + j, i + (j + 1) % n, i + n + (j + 1) % n, i + n + j], -1).reshape(-1, 4); return jala(nama, P, q, S, mat, None, None, badan_tulang(P[:, 1]), rk)
    pita('Sabuk', [(-279, -1), (-279.5, 2.6), (-282, 3.6), (-287, 3.8), (-292, 3.6), (-294.5, 2.6), (-295, -1)], bahan('Sabuk', srgb((92, 60, 50)), .5, bump=[(30, .1, 'noise')]))
    P, Qk, n = [], [], 0; kc = bahan('Kancing', srgb((204, 128, 88)), .3, lapis=.4)
    for yy in (-186, -214, -242, -268, -306, -338, -370, -402, -434): bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1); b = bpy.context.object; v = np.array([q.co for q in b.data.vertices]); f = [list(p.vertices) for p in b.data.polygons]; me = b.data; bpy.data.objects.remove(b); v = np.stack([v[:, 0] * 4.6, v[:, 1] * 4.6 + yy, v[:, 2] * 2.2 + float(M.depan(1.5, yy)) + 1.2], 1); oo = bpy.data.meshes.new('Kancing'); oo.from_pydata(B(v, S).tolist(), [], f); oo.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); oo.materials.append(kc); ob = bpy.data.objects.new('Kancing', oo); bpy.context.scene.collection.objects.link(ob); wb = badan_tulang(np.array([yy * 1.])); [ob.vertex_groups.new(name=k).add(list(range(len(v))), float(q[0]), 'REPLACE') for k, q in wb.items() if q[0] > 0]; ob.parent = rk; md = ob.modifiers.new('Rig', 'ARMATURE'); md.object = rk
    M = Medan((-166, -748, -162), (166, -470, 160), 2.2); M.loft([[-468,148,143,-146],[-520,150,146,-148],[-600,150,146,-147],[-680,150,144,-146],[-736,151,143,-146]], n=2.3, zc=0., k=1); M.bola((0, -752, 0), (146, 26, 138), 3, '-')
    for a, r, dl in ((.42, 1.6, 1.5), (-1.0, 4, 2.2), (1.25, 4, 2.2), (2.2, 5, 2.4), (-2.3, 5, 2.4), (.0, 5, 1.4)): M.rantai([(153 * np.sin(a * 1.0), yy, 149 * np.cos(a * 1.0) + r - dl) for yy in (-500, -740)], r, 9 if r > 2 else 2.5, '-')
    V, Q = M.mesh(); y = V[:, 1]; k = .8 * ss((-520 - y) / 120); l = ss((V[:, 0] + 45) / 90); jala('Rok', V, Q, S, bahan('Rok', srgb((80, 48, 38)), .85, sheen=.3, spek=.2, bump=[(6, .35, 'noise'), (90, .3, 'noise')]), None, None, dict(hips=1 - k, thigh_L=k * l, thigh_R=k * (1 - l)), rk)
    M = Medan((-124, -842, -70), (124, -690, 92), 1.7)
    for g in (1, -1): M.rantai([(g * 76, -700, -4), (g * 77, -760, -14), (g * 78, -800, -14)], [31, 24, 21], 5); M.bola((g * 79, -812, 6), (20, 14, 42), 8)
    V, Q = M.mesh(); f = ss((-775 - V[:, 1]) / 20); g = V[:, 0] > 0; jala('Kaki_Yati', V, Q, S, kulit, np.tile(srgb((214, 130, 84)), (len(V), 1)), None, dict(shin_L=(1 - f) * g, shin_R=(1 - f) * ~g, foot_L=f * g, foot_R=f * ~g), rk)
    M = Medan((-128, -842, -78), (128, -782, 100), 1.6)
    for g in (1, -1): M.bola((g * 81, -818, 14), (28, 20, 66), 4); M.bola((g * 79, -808, -34), (24, 24, 26), 8); M.bola((g * 78, -790, -8), (19.5, 17, 40), 4, '-')
    M.D = np.maximum(M.D, (-837 - M.G[1])[None, :, None]); V, Q = M.mesh(); g = V[:, 0] > 0; sol = ss((-827 - V[:, 1]) / 1.5); jala('Sepatu_Yati', V, Q, S, bahan('Sepatu', attr='warna', kasar=.4, lapis=.15), srgb((74, 42, 32)) * (1 - .6 * sol)[:, None], None, dict(foot_L=g * 1., foot_R=~g * 1.), rk)
