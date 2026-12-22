"""blender -b --factory-startup --python coba_kepala.py -- yati keluar.png [kunci=nilai,...;...] [arah,...]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, importlib
from kepala import Kepala, KUNCI
from pahat import ss
A = sys.argv[sys.argv.index('--') + 1:]; T = importlib.import_module('tokoh_' + A[0]); t0 = time.time(); K = Kepala(T.KEPALA, float(os.environ.get('H', .8))); print('kepala', len(K.V), 'titik', round(time.time() - t0, 1), 'dtk')
pose = [dict((k, float(v)) for k, v in (q.split('=') for q in p.split(',') if q)) for p in (A[2] if len(A) > 2 else '').split(';')]; arah = [float(v) for v in (A[3] if len(A) > 3 else '0,35,90').split(',')]
s = K.c['skala']; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; dasar = K.V + K.geser('tutup', K.V); G = {k: K.geser(k, K.V) for p in pose for k in p}; ke = lambda V: np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) * s
def mat(n, w, r=.5, sss=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*w, 1); b.inputs['Roughness'].default_value = r
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.012, .004, .0025); b.inputs['Subsurface Scale'].default_value = 1.
    return m
kulit = mat('kulit', (.72, .36, .20), .5); putih = mat('putih', (.8, .78, .74), .25); coklat = mat('iris', (.12, .04, .01), .2)
n = len(pose) * len(arah); jx = .33
for i, p in enumerate(pose):
    V = dasar + sum((G[k] * v for k, v in p.items()), np.zeros_like(dasar))
    for j, a in enumerate(arah):
        me = bpy.data.meshes.new('k'); me.from_pydata(ke(V), [], K.Q.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(K.Q), bool)); me.materials.append(kulit); o = bpy.data.objects.new('k', me); sc.collection.objects.link(o); o.location = (j * jx, 0, -i * .42); o.rotation_euler = (0, 0, np.radians(a))
        for g in (1, -1):
            for r, off, m in ((K.R, 0, putih), (7.6, K.R - 5.2, coklat)): bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r * s); b = bpy.context.object; b.data.polygons.foreach_set('use_smooth', np.ones(len(b.data.polygons), bool)); b.data.materials.append(m); b.parent = o; b.location = (K.pm[0] * g * s, -(K.pm[2] + off) * s, K.pm[1] * s)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .55, .62, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
for loc, e, sz in (((-1.2, -2, 1.6), 60, .8), ((2.2, -.6, .8), 26, .6)): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'AREA')); l.data.energy = e; l.data.size = sz; sc.collection.objects.link(l); l.location = loc; from mathutils import Vector; l.rotation_euler = (Vector((.3, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; W, H = jx * len(arah), .42 * len(pose); c.data.ortho_scale = max(W, H); c.location = ((len(arah) - 1) * jx / 2, -5, -.02 - (len(pose) - 1) * .21); c.rotation_euler = (np.pi / 2, 0, 0)
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SPP', 24)); sc.cycles.use_denoising = True; f = int(os.environ.get('PX', 420)) / jx; sc.render.resolution_x, sc.render.resolution_y = int(W * f), int(H * f); sc.view_settings.view_transform = 'Standard'; sc.render.filepath = A[1]; t0 = time.time(); bpy.ops.render.render(write_still=True); print('render', round(time.time() - t0, 1), 'dtk')
