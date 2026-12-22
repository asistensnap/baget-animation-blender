"""blender -b film.blend --python render3d.py -- waktu.json folder awal akhir langkah   (LEBAR=1080 SPP=48 GPU=1)"""
import sys, os, time, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, numpy as np
from mathutils import Matrix, Vector, Quaternion, Euler
import gerak3d
A = sys.argv[sys.argv.index('--') + 1:]; E = os.environ.get; sc = bpy.context.scene; G = gerak3d.buat(A[0], int(E('FPS', 24))); t = G['t']; n = len(t); DB = [int(x) for x in A[2].split(',') if x] if ',' in A[2] else list(range(int(A[2]), min(int(A[3]), n), int(A[4]) if len(A) > 4 else 1)); os.makedirs(A[1], exist_ok=True); RG = {q: bpy.data.objects['Rig_' + q] for q in ('Yati', 'Alin')}
KB = {q: [o.data.shape_keys.key_blocks for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys and o.parent == RG[q]] for q in RG}; MT = {q: [o for o in bpy.data.objects if o.name in (f'Mata_{q}_L', f'Mata_{q}_R')] for q in RG}; PM = {q: sum((o.location for o in MT[q]), Vector()) / 2 for q in RG}
for q, r in RG.items():
    for b in r.pose.bones: b.rotation_mode = 'QUATERNION'
R0 = {q: {b.name: b.matrix_local.to_3x3().to_quaternion() for b in r.data.bones} for q, r in RG.items()}; hr = bpy.data.objects['Rambut_Alin']; pa = hr.data.attributes['position'].data; H0 = np.empty(len(pa) * 3, np.float32); pa.foreach_get('vector', H0); H0 = H0.reshape(-1, 3); HW = np.empty(len(pa), np.float32); hr.data.attributes['ikut_dada'].data.foreach_get('value', HW)
def putar(v): return Euler([np.radians(float(x)) for x in v], 'XYZ').to_quaternion()
def pasang(q, i):
    for b, v in G['pose'][q].items(): R = R0[q][b]; RG[q].pose.bones[b].rotation_quaternion = R.inverted() @ putar(v[i]) @ R
def matriks(q, b): p = RG[q].pose.bones[b]; return np.array(p.matrix @ p.bone.matrix_local.inverted())
def bingkai(i):
    lam = {}
    for k, j in enumerate((max(i - 3, 0), max(i - 1, 0), i)): pasang('Alin', j); bpy.context.view_layer.update(); lam[k] = (matriks('Alin', 'head'), matriks('Alin', 'chest'))
    pasang('Yati', i); bpy.context.view_layer.update(); P = np.c_[H0, np.ones(len(H0))]; h0, h1, h2 = (P @ lam[k][0].T[:, :3] for k in range(3)); c = P @ lam[2][1].T[:, :3]; w = HW[:, None]; m = np.clip(w * 2.2, 0, 1); K = h2 * (1 - m) + (h1 * .5 + h0 * .5) * m; pa.foreach_set('vector', (K * (1 - .62 * w) + c * .62 * w).astype(np.float32).ravel()); hr.data.update_tag()
    for q in RG:
        W = G['wajah_' + q]
        for kb in KB[q]:
            for k in kb[1:]:
                if k.name in W: k.value = float(np.clip(W[k.name][i], -.5, 1.5))
        lw = 'Alin' if q == 'Yati' else 'Yati'; mw = RG[lw].matrix_world @ RG[lw].pose.bones['head'].matrix @ RG[lw].pose.bones['head'].bone.matrix_local.inverted(); s = mw @ PM[lw]; mh = RG[q].matrix_world @ RG[q].pose.bones['head'].matrix @ RG[q].pose.bones['head'].bone.matrix_local.inverted(); d = mh.inverted() @ s - PM[q]; az, el = np.arctan2(d.x, -d.y), np.arctan2(d.z, np.hypot(d.x, d.y)); g = float(G['pandang'][q][i]); lr = np.sin(np.floor(t[i] / .9) * 12.9) * .028; az = np.clip(az, -.33, .33) * g + (1 - g) * .20 + lr; el = np.clip(el, -.13, .13) * g + (1 - g) * .10
        for o in MT[q]: o.rotation_mode = 'XYZ'; o.rotation_euler = (-el, 0, az)
        for kb in KB[q]:
            for nm, v in (('lirik_atas', max(el, 0) * 2.2), ('lirik_bawah', max(-el, 0) * 2.2)):
                if nm in kb: kb[nm].value = v
    for a, z, p0, p1, s0, s1, l0, l1, fk in G['kamera']:
        if a <= t[i] < z: z = min(z, t[-1]); u = (t[i] - a) / (z - a); u = u * .85 + .15 * (3 * u * u - 2 * u ** 3); p, s = (Vector(np.array(x) * (1 - u) + np.array(y) * u) for x, y in ((p0, p1), (s0, s1))); C = sc.camera; C.location = p; C.rotation_euler = (s - p).to_track_quat('-Z', 'Y').to_euler(); C.data.lens = l0 + (l1 - l0) * u; r = RG[fk]; C.data.dof.focus_distance = (r.matrix_world @ r.pose.bones['head'].matrix @ r.pose.bones['head'].bone.matrix_local.inverted() @ PM[fk] - p).length - .02; C.data.dof.aperture_fstop = 2.4 if a == 0 else 3.2
    bpy.context.view_layer.update()
L = int(E('LEBAR', 1080)); sc.render.resolution_x, sc.render.resolution_y = L, L * 16 // 9; sc.cycles.samples = int(E('SPP', 48)); sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .02; sc.render.image_settings.file_format = 'PNG'
if E('CEPAT', '1') == '1':
    sc.render.hair_type = 'STRIP' if hasattr(sc.render, 'hair_type') else None; sc.cycles.max_bounces = 4; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    if hasattr(sc, 'cycles_curves'): sc.cycles_curves.shape = 'RIBBONS'
    sc.cycles.use_light_tree = E('POHON') == '1'
    for m in bpy.data.materials:
        m.cycles.emission_sampling = 'NONE'; b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
        if b: b.subsurface_method = 'BURLEY'
if E('GPU'):
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; sc.cycles.device = 'GPU'; sc.cycles.denoiser = 'OPTIX'; print('GPU', [d.name for d in p.devices if d.use])
elif E('T'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(E('T'))
if __name__ == '__main__':
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)      # prioritas rendah: PC tetap bisa dipakai
    print('bingkai', n, 'kamera', [(round(k[0], 2), k[-1]) for k in G['kamera']])
    for i in DB:
        f = os.path.join(os.path.abspath(A[1]), f'{i:04d}.png')
        if E('LANJUT') and os.path.exists(f): continue
        q = time.time(); bingkai(i); print('atur', round(time.time() - q, 1)); sc.render.filepath = f; bpy.ops.render.render(write_still=True); print('frame', i, round(time.time() - q, 1), flush=True)
