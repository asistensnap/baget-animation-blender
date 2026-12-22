"""blender -b --python rig_blender.py -- folder_kerja
Masukan : mesh.npz, tulang.json, depan.png, kiri.png, belakang.png, kotak.json
Hasil   : <nama>.blend, <nama>.glb, dan gambar pratinjau"""
import bpy, bmesh, json, sys, math
import numpy as np
from pathlib import Path
from mathutils import Matrix, Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bobot as bt

K = Path(sys.argv[sys.argv.index('--') + 1]); S = json.loads((K / 'tulang.json').read_text()); KT = json.loads((K / 'kotak.json').read_text()); NAMA = S['nama']
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
try:  # pakai GPU kalau tersedia
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'CUDA'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'CUDA'
    if any(d.type == 'CUDA' for d in pr.devices): sc.cycles.device = 'GPU'
except Exception as e: print('GPU Blender tidak dipakai:', e)
print('Blender memakai', sc.cycles.device)
B = lambda p: (p[0], -p[2], p[1])  # Y ke atas -> Z ke atas


def pilih(ob, *lain):
    bpy.ops.object.select_all(action='DESELECT')
    for o in (ob, *lain): o.select_set(True)
    bpy.context.view_layer.objects.active = ob


d = np.load(K / 'mesh.npz'); V = d['V']; V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
me = bpy.data.meshes.new(NAMA); me.from_pydata(V.tolist(), [], d['F'].tolist()); me.validate(); ob = bpy.data.objects.new(NAMA, me); sc.collection.objects.link(ob); pilih(ob)

# 1. Bersihkan: buang serpihan, sederhanakan, haluskan
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=0.0002); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
bagian = sorted([o for o in sc.objects if o.type == 'MESH'], key=lambda o: -len(o.data.vertices)); batas = len(bagian[0].data.vertices) * 0.004
for o in bagian[1:]:
    if len(o.data.vertices) < batas: bpy.data.objects.remove(o)
sisa = [o for o in sc.objects if o.type == 'MESH']; ob = max(sisa, key=lambda o: len(o.data.vertices)); pilih(ob, *sisa)
if len(sisa) > 1: bpy.ops.object.join()
ob.name = NAMA
if len(ob.data.polygons) > 60000:
    m = ob.modifiers.new('Ringkas', 'DECIMATE'); m.ratio = 60000 / len(ob.data.polygons); bpy.ops.object.modifier_apply(modifier=m.name)
bpy.ops.object.shade_smooth(); print('Muka mesh:', len(ob.data.polygons))


# 1b. Pisahkan lengan dari badan, supaya kebaya dan rok tidak ikut tertarik saat tangan bergerak
def larik(nama):
    im = bpy.data.images.load(str(K / f'{nama}.png'), check_existing=True); A = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(A); return A.reshape(im.size[1], im.size[0], -1)


def data_mesh(o):
    m = o.data; V = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', V); N = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('normal', N); E = np.empty(len(m.edges) * 2, int); m.edges.foreach_get('vertices', E); return V.reshape(-1, 3), N.reshape(-1, 3), E.reshape(-1, 2)


GB = {f: larik(f) for f in ('depan', 'kiri', 'belakang')}; V, N, E = data_mesh(ob); lo, hi = V.min(0), V.max(0)
nilai = bt.nilai_lengan(V, N, E, {t[0]: np.array(B(t[2:])) for t in S['tulang']}, bt.warna_titik(V, N, GB['depan'], GB['belakang'], KT, lo, hi)); label = bt.bersihkan((nilai > 0).astype(int), E)
bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); lv = bm.verts.layers.float.new('lengan'); lf = bm.faces.layers.int.new('bagian')
for v in bm.verts: v[lv] = float(label[v.index])
for f in bm.faces: f[lf] = int(sum(v[lv] for v in f.verts) * 2 > len(f.verts))
potong = [e for e in bm.edges if len(e.link_faces) == 2 and e.link_faces[0][lf] != e.link_faces[1][lf] and (e.verts[0].co.z + e.verts[1].co.z) / 2 < bt.KETIAK]
bmesh.ops.split_edges(bm, edges=potong); tambal = 0; tepi = {v for e in bm.edges if e.is_boundary for v in e.verts}
for v in bm.verts:
    if v.link_faces and v.co.z < bt.KETIAK: v[lv] = float(sum(f[lf] for f in v.link_faces) * 2 >= len(v.link_faces))
for bg in (0, 1):  # tutup bekas potongan di tiap sisi
    sisi = {e for e in bm.edges if e.is_boundary and e.link_faces[0][lf] == bg}
    while sisi:
        kel = [sisi.pop()]
        for e in kel:
            for v in e.verts:
                for q in v.link_edges:
                    if q in sisi: sisi.discard(q); kel.append(q)
        if len(kel) < 3: continue
        hit = {}
        for e in kel:
            for v in e.verts: hit[v] = hit.get(v, 0) + 1
        uj = [v for v, n in hit.items() if n == 1]
        while len(uj) >= 2:  # sambung ujung yang paling dekat supaya lubangnya tertutup
            a = uj.pop(); b = min(uj, key=lambda v: (v.co - a.co).length); uj.remove(b); kel.append(bm.edges.get((a, b)) or bm.edges.new((a, b)))
        baru = [g for g in bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=kel)['geom'] if isinstance(g, bmesh.types.BMFace)]
        if not baru:
            c = bm.verts.new(sum((v.co for v in hit), Vector()) / len(hit)); c[lv] = float(bg)
            for e in kel:
                if len(e.link_faces) < 2: baru.append(bm.faces.new((*e.verts, c)))
        for f in baru: f[lf] = bg; f.smooth = True
        tambal += len(baru)
sisa = [e for e in bm.edges if e.is_boundary]
if sisa:
    for f in bmesh.ops.triangulate(bm, faces=bmesh.ops.holes_fill(bm, edges=sisa, sides=0)['faces'])['faces']: f[lf] = int(sum(v[lv] for v in f.verts) > 1.5); f.smooth = True
bmesh.ops.delete(bm, geom=[e for e in bm.edges if e.is_wire], context='EDGES'); lihat, buang = set(), []
for v in bm.verts:  # buang serpihan kecil yang terlepas (anting di atas 1,1 m tetap disimpan)
    if v in lihat: continue
    lihat.add(v); pl = [v]
    for q in pl:
        for e in q.link_edges:
            w = e.other_vert(q)
            if w not in lihat: lihat.add(w); pl.append(w)
    if len(pl) < 150 and max(q.co.z for q in pl) < 1.1: buang += pl
bmesh.ops.delete(bm, geom=buang, context='VERTS'); dekat = {v for v in tepi if v.is_valid}
for _ in range(2): dekat |= {e.other_vert(v) for v in dekat for e in v.link_edges if e.calc_length() < 0.02}
for _ in range(10):  # haluskan tepi bekas potongan yang bergerigi
    baru = {v: sum((q.co for q in tt), Vector()) / len(tt) for v in dekat if (tt := [e.other_vert(v) for e in v.link_edges if e.calc_length() < 0.02])}
    for v, c in baru.items(): v.co = v.co.lerp(c, 0.5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); print('Serpihan dibuang:', len(buang), 'titik. Tepi terbuka:', len(sisa), '->', sum(e.is_boundary for e in bm.edges)); bm.to_mesh(ob.data); bm.free(); print('Mesh diperbaiki:', ob.data.validate(clean_customdata=False)); ob.data.update()
print(f'Lengan: {label.sum()} dari {len(label)} titik, dipotong {len(potong)} sisi, ditambal {tambal} muka')

# 2. Warna: proyeksikan gambar depan, samping, belakang lalu bakar ke satu tekstur
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003); bpy.ops.object.mode_set(mode='OBJECT')
co = np.array([v.co for v in ob.data.vertices]); lo, hi = co.min(0), co.max(0)
mt = bpy.data.materials.new('Proyeksi'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
geo = N('ShaderNodeNewGeometry'); pos = N('ShaderNodeSeparateXYZ'); nor = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], pos.inputs[0]); L(geo.outputs['Normal'], nor.inputs[0])


def rentang(sumber, a, b, c, e):
    n = N('ShaderNodeMapRange'); n.clamp = True; L(sumber, n.inputs['Value'])
    for k, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, e)): n.inputs[k].default_value = v
    return n.outputs['Result']


def hitung(op, a, b):
    n = N('ShaderNodeMath'); n.operation = op
    for i, x in enumerate((a, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L(x, n.inputs[i])
    return n.outputs[0]


def skala(v, f):
    n = N('ShaderNodeVectorMath'); n.operation = 'SCALE'; L(v, n.inputs[0]); L(f, n.inputs['Scale']); return n.outputs['Vector']


def tambah(a, b):
    n = N('ShaderNodeVectorMath'); n.operation = 'ADD'; L(a, n.inputs[0]); L(b, n.inputs[1]); return n.outputs['Vector']


warna = bobot = None; lgn = N('ShaderNodeAttribute'); lgn.attribute_name = 'lengan'
for f, sumbu, a, b, arah in [('depan', 0, lo[0], hi[0], [('Y', -1)]), ('belakang', 0, hi[0], lo[0], [('Y', 1)]), ('kiri', 1, lo[1], hi[1], [('X', 1), ('X', -1)])]:
    u0, v0, u1, v1 = KT[f]; c = N('ShaderNodeCombineXYZ')
    L(rentang(pos.outputs['XY'[sumbu]], a, b, u0, u1) if a < b else rentang(hitung('MULTIPLY', pos.outputs['XY'[sumbu]], -1.0), -a, -b, u0, u1), c.inputs['X']); L(rentang(pos.outputs['Z'], lo[2], hi[2], v0, v1), c.inputs['Y']); gb = []
    for ver, A in (('lengan', GB[f]), ('badan', bt.gambar_badan(GB[f], KT[f], GB['belakang'], KT['belakang'], f == 'kiri', hi[2] - lo[2]))):
        im = N('ShaderNodeTexImage'); im.extension = 'EXTEND'; im.image = bpy.data.images.new(f'{f}_{ver}', A.shape[1], A.shape[0]); im.image.pixels.foreach_set(A.astype(np.float32).ravel()); im.image.update(); L(c.outputs[0], im.inputs['Vector']); gb.append(im.outputs['Color'])
    gabung = tambah(skala(gb[0], lgn.outputs['Fac']), skala(gb[1], hitung('SUBTRACT', 1.0, lgn.outputs['Fac'])))
    for s, t in arah:
        w = hitung('POWER', hitung('MAXIMUM', hitung('MULTIPLY', nor.outputs[s], float(t)), 0.0), 3.0 if f == 'kiri' else 2.0); w = hitung('ADD', w, 1e-2 if f == 'kiri' else 1e-4); k = skala(gabung, w)
        warna = k if warna is None else tambah(warna, k); bobot = w if bobot is None else hitung('ADD', bobot, w)
em = N('ShaderNodeEmission'); L(skala(warna, hitung('DIVIDE', 1.0, bobot)), em.inputs['Color']); out = N('ShaderNodeOutputMaterial'); L(em.outputs[0], out.inputs['Surface'])
bk = bpy.data.images.new(f'{NAMA}_warna', 2048, 2048); tj = N('ShaderNodeTexImage'); tj.image = bk; nt.nodes.active = tj; ob.data.materials.clear(); ob.data.materials.append(mt)
sc.cycles.samples = 4; pilih(ob); bpy.ops.object.bake(type='EMIT', margin=8); bk.filepath_raw = str(K / f'{NAMA}_warna.png'); bk.file_format = 'PNG'; bk.save(); bk.pack()
jd = bpy.data.materials.new(f'{NAMA}_material'); jd.use_nodes = True; ps = jd.node_tree.nodes['Principled BSDF']; ps.inputs['Roughness'].default_value = 0.75; ti = jd.node_tree.nodes.new('ShaderNodeTexImage'); ti.image = bk; jd.node_tree.links.new(ti.outputs['Color'], ps.inputs['Base Color']); ob.data.materials[0] = jd

# 3. Rangka: nama dan letak tulang sama dengan versi Three.js
ar = bpy.data.armatures.new('Rig'); rg = bpy.data.objects.new(f'Rig_{NAMA}', ar); sc.collection.objects.link(rg); pilih(rg); bpy.ops.object.mode_set(mode='EDIT')
T = [t for t in S['tulang'] if not t[0].startswith(('eye', 'lid'))]; P = {t[0]: Vector(B(t[2:])) for t in T}; anak = {}
for t in T: anak.setdefault(t[1], []).append(t[0])
UTAMA = {'root': None, 'hips': 'spine', 'chest': 'neck', 'head': None, 'hand_L': None, 'hand_R': None}
for n, induk, *_ in T:
    b = ar.edit_bones.new(n); b.head = P[n]; a = UTAMA.get(n, (anak.get(n) or [None])[0])
    if a: b.tail = P[a]
    elif n == 'root': b.tail = P[n] + Vector((0, -0.2, 0))
    elif n == 'head': b.tail = P[n] + Vector((0, 0, 0.32))
    elif n.startswith('foot'): b.tail = P[n] + Vector((0, -0.16, -0.05))
    elif n.startswith('hand'): b.tail = P[n] + Vector((0, 0, -0.08))
    else: b.tail = P[n] + (P[n] - P[induk]).normalized() * 0.04
    if induk: b.parent = ar.edit_bones[induk]
ar.edit_bones['root'].use_deform = False; bpy.ops.object.mode_set(mode='OBJECT')

# Bobot dihitung per bagian: lengan hanya ikut tulang lengan, badan dan rok hanya ikut tulang badan
V, N, E = data_mesh(ob); lgv = np.empty(len(V), np.float32); ob.data.attributes['lengan'].data.foreach_get('value', lgv)
W = bt.bobot(V, lgv, {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in ar.bones}, E); nm = list(W); Q = np.array([W[n] for n in nm]).T; Q[Q < np.sort(Q, 1)[:, [-4]]] = 0; Q[Q < 0.004] = 0; Q /= Q.sum(1, keepdims=True); ob.vertex_groups.clear()
for j, n in enumerate(nm):
    g = ob.vertex_groups.new(name=n)
    for i in np.nonzero(Q[:, j])[0]: g.add([int(i)], float(Q[i, j]), 'REPLACE')
ob.parent = rg; md = ob.modifiers.new('Rig', 'ARMATURE'); md.object = rg

# 4. Simpan model
bpy.context.preferences.filepaths.save_version = 0; (K / f'{NAMA}-AI.blend1').unlink(missing_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(K / f'{NAMA}-AI.blend')); bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=str(K / f'{NAMA}-AI.glb'), export_format='GLB', export_yup=True, export_apply=False)

# 5. Gambar pratinjau: diam dari 3 sisi, lalu satu pose untuk menguji rig
w = bpy.data.worlds.new('Dunia'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.85, 0.8, 0.73, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.7
sun = bpy.data.objects.new('Lampu', bpy.data.lights.new('Lampu', 'SUN')); sun.data.energy = 2.5; sun.rotation_euler = (0.8, 0.1, 0.5); sc.collection.objects.link(sun)
km = bpy.data.objects.new('Kamera', bpy.data.cameras.new('Kamera')); sc.collection.objects.link(km); sc.camera = km; km.data.lens = 70; sc.render.resolution_x, sc.render.resolution_y = 480, 720; sc.cycles.samples = 48; sc.view_settings.view_transform = 'Standard'
t = Vector((0, 0, S['tinggi'] / 2))


def foto(nama, sudut):
    km.location = t + Vector((math.sin(sudut) * 5.2, -math.cos(sudut) * 5.2, 0.15)); km.rotation_euler = (t - km.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = str(K / nama); bpy.ops.render.render(write_still=True)


foto('lihat-1-depan.png', 0); foto('lihat-2-samping.png', -math.pi / 2); foto('lihat-3-belakang.png', math.pi)


def putar(n, sumbu, derajat):  # putar tulang memakai sumbu dunia
    b = rg.pose.bones[n]; M = b.bone.matrix_local.to_3x3(); b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (M.inverted() @ Matrix.Rotation(math.radians(derajat), 3, sumbu) @ M).to_quaternion()


def pose(nama, sudut, *gerak):
    for b in rg.pose.bones: b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (1, 0, 0, 0)
    for g in gerak: putar(*g)
    bpy.context.view_layer.update(); ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); G = np.empty(len(ev.data.vertices) * 3); ev.data.vertices.foreach_get('co', G); G = G.reshape(-1, 3)
    a, b = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1), np.linalg.norm(G[E[:, 0]] - G[E[:, 1]], axis=1); buruk = (b > 3 * a) & (b > 0.03)
    print(f'UJI {nama}: sisi melar {buruk.sum()} dari {len(E)}, terpanjang {b.max() * 100:.1f} cm', 'tinggi:', np.round(np.unique(np.round(V[E[buruk, 0], 2], 1)), 1).tolist())
    if sudut is not None: foto(nama, sudut)


pose('lihat-4-rentang.png', 0.0, ('upper_arm_L', 'Y', -75), ('upper_arm_R', 'Y', 75)); foto('lihat-5-rentang-samping.png', -1.0)
pose('lihat-6-jalan.png', 0.7, ('upper_arm_L', 'X', 32), ('upper_arm_R', 'X', -32), ('forearm_L', 'X', -15), ('forearm_R', 'X', -25), ('thigh_L', 'X', -22), ('thigh_R', 'X', 20), ('shin_R', 'X', 18), ('head', 'Z', 15))
pose('lihat-7-tunjuk.png', -0.5, ('upper_arm_R', 'X', -70), ('forearm_R', 'X', -20), ('upper_arm_L', 'Y', -30), ('forearm_L', 'Y', 75), ('chest', 'X', 6), ('head', 'X', 5))
print('SELESAI')
