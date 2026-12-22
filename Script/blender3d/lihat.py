"""Render cek cepat dari .blend: blender -b model.blend --python lihat.py -- keluar.png kunci=nilai,... sudut kepala|badan|tangan"""
import sys, os, time, warnings; warnings.filterwarnings('ignore'); import bpy, numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; sc = bpy.context.scene; E = os.environ.get
p = {k: float(v) for k, v in (q.split('=') for q in A[1].split(',') if q)}
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks[1:]: k.value = p.get(k.name, 0)
for rk in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
    for n, v in (q.split('=') for q in E('POSE', '').split(',') if q): b = rk.pose.bones[n]; b.rotation_mode = 'XYZ'; b.rotation_euler = np.radians([float(x) for x in v.split('/')])
sudut = np.radians(float(A[2])); tm = sc['tinggi_mata']; fokus = A[3]; pus = Vector((.29 if fokus == 'tangan' else 0, 0, {'kepala': tm - .02, 'badan': tm * .58, 'tangan': tm * .46}[fokus])); jr = float(E('JR', {'kepala': 1.25, 'badan': 4.4, 'tangan': 1.6}[fokus]))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .68, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; pl = pus if fokus == 'kepala' else Vector((0, 0, tm * .75))
def lampu(loc, e, sz, w=(1, 1, 1)): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); l.data.energy = e; l.data.size = sz; l.data.color = w; sc.collection.objects.link(l); l.location = pl + Vector(loc); l.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
lampu((-1.1, -1.7, 1.2), 46, .7, (1, .93, .84)); lampu((1.6, -1.2, .3), 12, 1., (.85, .92, 1)); lampu((.9, 1.6, 1.3), 60, .5, (1, .86, .66))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 85; c.location = pus + Vector((np.sin(sudut) * jr, -np.cos(sudut) * jr, .03)); c.rotation_euler = (pus - c.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(E('SPP', 16)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(E('T', 2)); q = int(E('PX', 480)); sc.render.resolution_x, sc.render.resolution_y = q, int(q * 1.2); sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.render.filepath = os.path.abspath(A[0]); t0 = time.time(); bpy.ops.render.render(write_still=True); print('render', round(time.time() - t0, 1))
