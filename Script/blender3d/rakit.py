"""Merakit tokoh di Blender: mesh + warna + ekspresi (shape key) + tulang + rambut helai."""
import bpy, numpy as np
from pahat import ss, kurva
srgb = lambda c: np.where(np.asarray(c, float) / 255 <= .04045, np.asarray(c, float) / 255 / 12.92, ((np.asarray(c, float) / 255 + .055) / 1.055) ** 2.4)
def B(V, s): V = np.asarray(V, float); return np.stack([V[..., 0], -V[..., 2], V[..., 1]], -1) * s
def bahan(nama, warna=(.5, .5, .5), kasar=.5, attr=None, sss=0., rad=(.012, .004, .0025), logam=0., lapis=0., bump=None, sheen=0., gambar=None, spek=.5):
    """bump = [(skala, kuat, jenis)] memakai letak asal 'asal' supaya pola tidak berenang saat wajah bergerak."""
    m = bpy.data.materials.new(nama); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; I = b.inputs; I['Base Color'].default_value = (*warna, 1); I['Roughness'].default_value = kasar; I['Metallic'].default_value = logam; I['Coat Weight'].default_value = lapis; I['Coat Roughness'].default_value = .08; I['Specular IOR Level'].default_value = spek
    if sheen: I['Sheen Weight'].default_value = sheen; I['Sheen Roughness'].default_value = .45
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = rad; I['Subsurface Scale'].default_value = 1.
    if attr: a = N.new('ShaderNodeAttribute'); a.attribute_name = attr; L.new(a.outputs['Color'], I['Base Color'])
    if gambar is not None: t = N.new('ShaderNodeTexImage'); t.image = gambar; L.new(t.outputs['Color'], I['Base Color'])
    if bump:
        a = N.new('ShaderNodeAttribute'); a.attribute_name = 'asal'; nrm = None
        for sk, kuat, jenis in bump:
            q = N.new('ShaderNodeTexVoronoi' if jenis == 'pori' else 'ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sk; L.new(a.outputs['Vector'], q.inputs['Vector']); d = N.new('ShaderNodeBump'); d.inputs['Strength'].default_value = kuat; d.inputs['Distance'].default_value = .0012
            if jenis != 'pori': q.inputs['Detail'].default_value = 3
            L.new(q.outputs[0], d.inputs['Height'])
            if nrm: L.new(nrm.outputs[0], d.inputs['Normal'])
            nrm = d
        L.new(nrm.outputs[0], I['Normal'])
    return m
def jala(nama, V, Q, s, mat, warna=None, kunci=None, bobot=None, rangka=None, uv=None, asal=None):
    """V dalam u. kunci = {nama: geseran}. bobot = {tulang: larik}."""
    me = bpy.data.meshes.new(nama); V = np.asarray(V, float); P = B(V, s); Q = np.asarray(Q); k = Q.shape[1]; me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(Q.size); me.loops.foreach_set('vertex_index', Q.astype(np.int32).ravel()); me.polygons.add(len(Q)); me.polygons.foreach_set('loop_start', np.arange(0, Q.size, k, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(Q), bool)); me.materials.append(mat)
    a = me.attributes.new('asal', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', B(asal if asal is not None else V, .01).astype(np.float32).ravel())
    if warna is not None: a = me.attributes.new('warna', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[warna, np.ones(len(V))].astype(np.float32).ravel())
    if uv is not None: l = me.uv_layers.new(name='UV'); l.data.foreach_set('uv', (np.asarray(uv) if len(uv) == Q.size else np.asarray(uv)[Q.ravel()]).astype(np.float32).ravel())
    o = bpy.data.objects.new(nama, me); bpy.context.scene.collection.objects.link(o)
    if kunci:
        o.shape_key_add(name='Basis', from_mix=False)
        for n, D in kunci.items(): b = o.shape_key_add(name=n, from_mix=False); b.slider_min, b.slider_max = -1.5, 2; b.points.foreach_set('co', B(V + D, s).astype(np.float32).ravel())
    if bobot:
        for n, w in bobot.items():
            w = np.asarray(w, float); g = o.vertex_groups.new(name=n); q = np.round(w * 100).astype(int)
            for v in np.unique(q[q > 0]): g.add(np.nonzero(q == v)[0].tolist(), v / 100, 'REPLACE')
    if rangka is not None: o.parent = rangka; m = o.modifiers.new('Rig', 'ARMATURE'); m.object = rangka
    return o
def uv_baju(V, Q, L, ulang, batas, sumbu, ulang_l=1, lurus=None):
    """UV per sudut: badan = tabung (ulang x keliling), lengan = tabung sendiri; sambungannya seperti jahitan baju.
    batas(y) = |x| mulai lengan; sumbu = (titik, arah) lengan kanan penonton."""
    P = V[Q]; c = P.mean(1); le = np.abs(c[:, 0]) > batas(c[:, 1]); g = np.where(c[:, 0] > 0, 1., -1.)[:, None]; a = np.arctan2(P[..., 0], P[..., 2]); v = P[..., 1] / L; k = 0 if not lurus else np.arcsin(np.clip(P[..., 0] / lurus, -1, 1)); a = a if not lurus else a + ss((P[..., 1] + 208) / 40) * (np.where(P[..., 2] > -12, k, np.where(P[..., 0] > 0, np.pi, -np.pi) - k) - a); e, d = np.array(sumbu[0], float), np.array(sumbu[1], float); d = d / np.linalg.norm(d); e1 = np.cross(d, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); q = P * np.stack([g, g * 0 + 1, g * 0 + 1], -1) - e; al = np.arctan2(q @ e2, q @ e1); A = np.where(le[:, None], al, a); A = np.where((A.max(1) - A.min(1) > np.pi)[:, None] & (A < 0), A + 2 * np.pi, A)
    return np.stack([A / (2 * np.pi) * np.where(le[:, None], ulang_l, ulang), np.where(le[:, None], q @ d / L + .37 + .21 * g, v)], -1).reshape(-1, 2)
def helai(nama, S, r, s, mat, induk=None, tulang=None, attr=None):
    """Rambut: S = (banyak helai, titik, 3) dalam u; r = tebal per titik (u)."""
    n, k, _ = S.shape; c = bpy.data.hair_curves.new(nama); c.add_curves([k] * n); c.attributes['position'].data.foreach_set('vector', B(S.reshape(-1, 3), s).astype(np.float32).ravel()); q = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); q.data.foreach_set('value', (np.broadcast_to(r, (n, k)) * s).astype(np.float32).ravel())
    for nm, v in (attr or {}).items(): a = c.attributes.new(nm, 'FLOAT', 'POINT' if v.size == n * k else 'CURVE'); a.data.foreach_set('value', v.astype(np.float32).ravel())
    c.materials.append(mat); o = bpy.data.objects.new(nama, c); bpy.context.scene.collection.objects.link(o)
    if induk is not None: ikat(o, induk, tulang)
    return o
def ikat(o, rangka, tulang):
    """Tempelkan benda ke satu tulang tanpa mengubah letaknya."""
    b = rangka.data.bones[tulang]; o.parent = rangka; o.parent_type = 'BONE'; o.parent_bone = tulang; from mathutils import Matrix; o.matrix_parent_inverse = (rangka.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
def bahan_rambut(nama, gelap, terang, kasar=.32, kunci=None):
    m = bpy.data.materials.new(nama); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); h = N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; i = N.new('ShaderNodeHairInfo'); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*gelap, 1); r.color_ramp.elements[1].color = (*terang, 1); L.new(i.outputs['Random'], r.inputs[0]); L.new(r.outputs[0], h.inputs['Color']); h.inputs['Roughness'].default_value = kasar; h.inputs['Radial Roughness'].default_value = .4; h.inputs['Random Roughness'].default_value = .3
    L.new(h.outputs[0], N['Material Output'].inputs[0]); return m
def bulu(P, D, panjang, tebal, n=5, lengkung=None):
    """Helai pendek dari mesh (alis, bulu mata): P pangkal, D arah, lengkung = geser ujung. Keluar V, Q."""
    m = len(P); t = np.linspace(0, 1, n)[None, :, None]; D = D / np.linalg.norm(D, axis=1, keepdims=True); C = P[:, None] + D[:, None] * t * panjang[:, None, None] + (0 if lengkung is None else lengkung[:, None] * t ** 2); a = np.cross(D, np.array([0, 0, 1.]) + 1e-3); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(D, a); r = tebal[:, None, None] * (1 - .85 * t ** 1.6); V = np.stack([C + r * (a[:, None] * np.cos(q) + b[:, None] * np.sin(q)) for q in np.arange(3) * 2 * np.pi / 3], 2)
    i = np.arange(m)[:, None, None] * n * 3 + np.arange(n - 1)[None, :, None] * 3; j = np.arange(3)[None, None]; k = (j + 1) % 3; Q = np.stack([i + j, i + k, i + 3 + k, i + 3 + j], -1); return V.reshape(-1, 3), Q.reshape(-1, 4)
def rangka(nama, T, s):
    """T = [(nama, induk, kepala, ekor)] dalam u."""
    a = bpy.data.armatures.new(nama); o = bpy.data.objects.new(nama, a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t in T:
        b = a.edit_bones.new(n); b.head = B(h, s); b.tail = B(t, s)
        if p: b.parent = a.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False); return o
def bola_mata(nama, pusat, R, iris, pupil, s, warna, rk, tulang):
    """Bola mata dengan kornea menonjol; warna iris dari letak titik."""
    n, k = 96, 72; th = np.linspace(0, np.pi, k); q = np.linspace(0, np.pi / 2.2, 1); a = np.arccos(np.linspace(1, -1, k)) if False else np.pi * (np.linspace(0, 1, k) ** 1.5); f = np.arange(n) * 2 * np.pi / n; A, F = np.meshgrid(a, f, indexing='ij'); d = np.stack([np.sin(A) * np.cos(F), np.sin(A) * np.sin(F), np.cos(A)], -1); ro = R * np.sin(A) * (A < np.pi / 2) + 99 * (A >= np.pi / 2); V = (d * R).reshape(-1, 3); i, j = np.arange(k - 1)[:, None] * n, np.arange(n)[None]; Q = np.stack([i + j, i + n + j, i + n + (j + 1) % n, i + (j + 1) % n], -1).reshape(-1, 4)
    ro = ro.ravel(); g = np.tile(f, (k, 1)).ravel(); t = ro / iris; r1, r2, r3 = warna; serat = .5 + .5 * np.sin(g * 23 + 2 * np.sin(g * 7)); C = np.tile(srgb((250, 247, 243)), (len(V), 1)); C = C * (1 - .06 * ss((ro - iris) / (R * .6)))[:, None]; W = srgb(r1) * (1 - ss((t - .45) / .5))[:, None] + srgb(r2) * ss((t - .45) / .5)[:, None]; W = W * (.75 + .45 * serat * ss((t - .4) / .3))[:, None] * (1 + .9 * ss(-np.sin(g) * .8) * ss((t - .5) / .3))[:, None]; W = np.where((t > .86)[:, None], W * (1 - .75 * ss((t - .86) / .14))[:, None], W); W = np.where((ro < pupil)[:, None], srgb((8, 5, 5)), W); m = ss((iris + .25 - ro) / .5)[:, None]; C = C * (1 - m) + W * m; V[:, 2] -= .9 * np.clip(1 - (ro / iris) ** 2, 0, 1) * 1.2
    mt = bahan('Mata', attr='warna', kasar=.35); mb = mt.node_tree.nodes['Principled BSDF']; mt.node_tree.links.new(mb.inputs['Base Color'].links[0].from_socket, mb.inputs['Emission Color']); mb.inputs['Emission Strength'].default_value = .20      # mata tetap cerah di tempat teduh
    o = jala(nama, V, Q, s, mt, C); o.location = B(pusat, s); u = V.copy(); lr = np.linalg.norm(d * R, axis=-1).ravel(); kv = (d * (R + .12)).reshape(-1, 3); kv[:, 2] += 1.5 * np.clip(1 - (ro / (iris * 1.12)) ** 2, 0, 1); kc = bpy.data.materials.get('Kornea')
    if not kc: kc = bpy.data.materials.new('Kornea'); kc.use_nodes = True; N, L = kc.node_tree.nodes, kc.node_tree.links; N.remove(N['Principled BSDF']); t1, g1, mx, fr = (N.new(q) for q in ('ShaderNodeBsdfTransparent', 'ShaderNodeBsdfGlossy', 'ShaderNodeMixShader', 'ShaderNodeFresnel')); g1.inputs['Roughness'].default_value = .03; fr.inputs[0].default_value = 1.42; L.new(fr.outputs[0], mx.inputs[0]); L.new(t1.outputs[0], mx.inputs[1]); L.new(g1.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0])
    h = jala(nama + '_kornea', kv, Q, s, kc); h.parent = o; kl = bpy.data.materials.get('Kilau')
    if not kl: kl = bahan('Kilau'); kb = kl.node_tree.nodes['Principled BSDF'].inputs; kb['Emission Color'].default_value = (1, .98, .95, 1); kb['Emission Strength'].default_value = 1.6; kb['Base Color'].default_value = (0, 0, 0, 1)
    for kx, ky, kr in ((-.40, .46, .21), (.36, -.42, .09)):
        q = np.linspace(0, 2 * np.pi, 24, endpoint=False); kp = np.array([[kx * iris, ky * iris]] + [[kx * iris + kr * iris * np.cos(v), ky * iris + kr * iris * np.sin(v)] for v in q]); rr = np.hypot(*kp.T); kz = np.sqrt((R + .2) ** 2 - rr ** 2) + 1.5 * np.clip(1 - (rr / (iris * 1.12)) ** 2, 0, 1) + .12; f = np.array([[0, i + 1, (i + 1) % 24 + 1] for i in range(24)]); kk = jala(nama + '_kilau', np.c_[kp, kz], f, s, kl); kk.parent = o; kk.visible_shadow = False
    bpy.context.view_layer.update(); ikat(o, rk, tulang); return o
