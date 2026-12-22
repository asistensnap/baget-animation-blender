"""Susun film: gang + cahaya + kamera + dua tokoh.
   blender -b --factory-startup --python adegan.py -- yati.blend alin.blend film.blend"""
import sys, os, warnings; warnings.filterwarnings('ignore'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, numpy as np
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; LOK = 'D:/Baget Animation Blender/02-Lokasi/gang-siang.jpeg'
# ukuran gambar gang: garis cakrawala y=495, titik hilang x=692, fokus 1095 px, tinggi kamera 1.35 m, jarak ke tokoh 5.6 m
W0, H0, FX, CX, CY, HK, JR = 1408, 768, 1095., 692., 495., 1.35, 5.6
tokoh = bpy.data.collections.new('Tokoh'); sc.collection.children.link(tokoh)
for f, nm, x, y, putar in ((A[0], 'Rig_Yati', -.31, .0, 40), (A[1], 'Rig_Alin', .31, .05, -38)):
    with bpy.data.libraries.load(f) as (a, b): b.objects = a.objects
    for o in b.objects: tokoh.objects.link(o)
    r = bpy.data.objects[nm]; r.location.x, r.location.y = x, y; r.rotation_euler.z = np.radians(putar)
    for o in b.objects:
        if o.name.startswith('Rambut_Alin'): o.location = r.location; o.rotation_euler = r.rotation_euler
ac = bpy.data.objects.new('Acuan_gang', None); sc.collection.objects.link(ac); ac.location = (0, -JR, HK); ac.rotation_euler = (np.pi / 2, 0, 0); im = bpy.data.images.load(LOK); im.pack()
def bahan_proyeksi(nama, terang, lantai):
    m = bpy.data.materials.new(nama); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); c = N.new('ShaderNodeTexCoord'); c.object = ac; s = N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['Object'], s.inputs[0])
    def mt(op, a, b): q = N.new('ShaderNodeMath'); q.operation = op; [L.new(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return q.outputs[0]
    z = mt('MULTIPLY', s.outputs[2], -1.); u = mt('ADD', mt('MULTIPLY', mt('DIVIDE', s.outputs[0], z), FX / W0), CX / W0); v = mt('ADD', mt('MULTIPLY', mt('DIVIDE', s.outputs[1], z), FX / H0), 1 - CY / H0); k = N.new('ShaderNodeCombineXYZ'); L.new(u, k.inputs[0]); L.new(v, k.inputs[1]); t = N.new('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; t.interpolation = 'Cubic'; L.new(k.outputs[0], t.inputs[0]); e = N.new('ShaderNodeBsdfDiffuse' if lantai else 'ShaderNodeEmission'); g = N.new('ShaderNodeVectorMath'); g.operation = 'SCALE'; g.inputs['Scale'].default_value = terang; L.new(t.outputs[0], g.inputs[0]); L.new(g.outputs[0], e.inputs[0]); L.new(e.outputs[0], N['Material Output'].inputs[0]); return m
def bidang(nama, P, m):
    me = bpy.data.meshes.new(nama); me.from_pydata(P, [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new(nama, me); sc.collection.objects.link(o); return o
em = bahan_proyeksi('Gang', 1.12, False); lt = bahan_proyeksi('Jalan', .62, True); y0, y1 = -4.6, 26.
bidang('Lantai', [(-2.1, y0, 0), (2., y0, 0), (2., y1, 0), (-2.1, y1, 0)], lt)
for q in (bidang('Kiri', [(-2.1, y0, 0), (-2.1, y1, 0), (-2.1, y1, 14), (-2.1, y0, 14)], em), bidang('Kanan', [(2., y0, 0), (2., y1, 0), (2., y1, 14), (2., y0, 14)], em), bidang('Ujung', [(-2.1, y1, 0), (2., y1, 0), (2., y1, 14), (-2.1, y1, 14)], em)): q.visible_diffuse = False; q.visible_shadow = False; q.visible_transmission = False
w = bpy.data.worlds.new('Langit'); sc.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; b = N['Background']; c = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value = -1; L.new(c.outputs['Generated'], s.inputs[0]); L.new(s.outputs[2], q.inputs[0]); L.new(q.outputs[0], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (.34, .27, .20, 1); e[1].color = (.46, .66, 1., 1); e.new(.46).color = (.40, .34, .26, 1); e.new(.62).color = (.62, .70, .74, 1); L.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = .62
def lampu(nama, jenis, loc, ke, e, w, sz=None, khusus=True):
    l = bpy.data.objects.new(nama, bpy.data.lights.new(nama, jenis)); l.data.energy = e; l.data.color = w; sc.collection.objects.link(l); l.location = loc; l.rotation_euler = (Vector(ke) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if jenis == 'SUN': l.data.angle = np.radians(4)
    else: l.data.size = sz
    if khusus: l.light_linking.receiver_collection = tokoh
    return l
lampu('Matahari', 'SUN', (1.6, 2.2, 3.4), (0, 0, 1), 3.0, (1, .88, .70), khusus=False); lampu('Kunci', 'AREA', (-1.7, -2.6, 2.7), (0, 0, 1.2), 78, (1, .95, .88), 1.1); lampu('Isi', 'AREA', (2.2, -2.2, 1.5), (.1, 0, 1.2), 20, (.84, .92, 1), 1.4)
K = bpy.data.objects.new('Kamera', bpy.data.cameras.new('Kamera')); sc.collection.objects.link(K); sc.camera = K; K.data.sensor_fit = 'VERTICAL'; K.data.sensor_height = 36; K.data.dof.use_dof = True; K.data.dof.aperture_fstop = 2.0
sc.render.engine = 'CYCLES'; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 12; sc.cycles.sample_clamp_indirect = 4; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.render.use_persistent_data = True
bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[2]), compress=True); print('adegan jadi', len(bpy.data.objects))
