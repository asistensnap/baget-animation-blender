"""Buat model lalu simpan: blender -b --factory-startup --python buat.py -- yati keluar.blend [h]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, importlib, warnings; warnings.filterwarnings('ignore')
A = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time(); m = importlib.import_module(A[0])
if os.environ.get('PROFIL'):
    import cProfile, pstats; p = cProfile.Profile(); p.enable(); m.buat(float(A[2]) if len(A) > 2 else .8); p.disable(); pstats.Stats(p).sort_stats('tottime').print_stats(14)
else: m.buat(float(A[2]) if len(A) > 2 else .8)
bpy.context.scene['tinggi_mata'] = m.TINGGI_MATA; print('rakit', round(time.time() - t0, 1)); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[1]), compress=False); print('simpan', round(time.time() - t0, 1))
