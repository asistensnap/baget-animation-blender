"""python buat_notebook.py  -> Bu-Yati-3D.ipynb (satu file, gambar sudah di dalam)"""
import base64, json, re, subprocess
from pathlib import Path
D = Path(__file__).parent; A = D.parents[1]; G = A / '01-Karakter/Bu-Yati/1-gambar/sisi'; NAMA, TINGGI = 'Bu-Yati', 1.598
js = subprocess.run(['node', '--input-type=module', '-e', "import {readFileSync} from 'node:fs'; const s=readFileSync('src/bu-yati.js','utf8'); const a=s.indexOf('const PUSAT'), b=s.indexOf('// ---------- Kepala'); const MY=+s.match(/const MY = ([\\d.]+)/)[1]; console.log(JSON.stringify(new Function('MY', s.slice(a,b).replace('export const','const')+';return TULANG')(MY)))"], cwd=D.parent / 'threejs', capture_output=True, text=True, check=True).stdout
def jpg(n): return base64.b64encode(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(G / n), '-q:v', '1', '-pix_fmt', 'yuvj444p', '-f', 'mjpeg', '-'], capture_output=True, check=True).stdout).decode()
GB = {k: jpg(f'badan-{k}.png') for k in ('depan', 'kiri', 'belakang')}
sel = []
def md(t): sel.append({'cell_type': 'markdown', 'metadata': {}, 'source': t.strip().splitlines(True)})
def py(t): sel.append({'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': t.strip().splitlines(True)})
md('''# Bu Yati: gambar menjadi model 3D dengan rig
**Google Colab:** pilih Runtime > Change runtime type > T4 GPU, lalu Runtime > Run all.

**Kaggle:** di Settings pilih Accelerator GPU T4 x2 dan nyalakan Internet, lalu Run All.

Hasil akhirnya `Bu-Yati-AI.zip`. Di Colab ada di panel Files, di Kaggle ada di Output.

Alat: [TripoSG](https://github.com/VAST-AI-Research/TripoSG) (lisensi MIT) dan [Blender](https://www.blender.org).''')
md('## 1. Cek GPU dan internet')
py('''import subprocess, sys, os, json, base64, io, shutil, urllib.request
from pathlib import Path
import torch
assert torch.cuda.is_available(), 'GPU belum aktif. Colab: Runtime > Change runtime type > T4 GPU. Kaggle: Settings > Accelerator.'
print('GPU:', torch.cuda.get_device_name(0), round(torch.cuda.get_device_properties(0).total_memory / 1e9), 'GB')
try: urllib.request.urlopen('https://huggingface.co', timeout=15)
except Exception as e: raise SystemExit(f'Internet belum aktif. Buka Settings > Internet. ({e})')
KERJA = Path('/kaggle/working') if Path('/kaggle/working').exists() else Path('/content'); os.chdir(KERJA); K = KERJA / 'hasil'; K.mkdir(exist_ok=True); LIB = '/tmp/lib'
def jalankan(p, **k):
    r = subprocess.run(p, shell=isinstance(p, str), text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **k)
    print(r.stdout[-3500:]); assert r.returncode == 0, 'Langkah ini gagal. Salin pesan di atas dan kirim ke Claude.' ''')
md('## 2. Pasang alat (beberapa menit)')
py('''if not Path('TripoSG').exists(): jalankan('git clone -q --depth 1 https://github.com/VAST-AI-Research/TripoSG.git')
# Versi dikunci dan dipisah, supaya tidak bentrok dengan bawaan Kaggle
jalankan([sys.executable, '-m', 'pip', 'install', '-q', '--no-deps', '--target', LIB, 'diffusers==0.32.2', 'transformers==4.49.0', 'tokenizers==0.21.1', 'huggingface_hub==0.29.3', 'accelerate==1.4.0', 'peft==0.14.0', 'jaxtyping==0.2.38', 'wadler-lindig==0.1.3', 'typeguard==4.4.2', 'omegaconf==2.3.0', 'antlr4-python3-runtime==4.9.3', 'einops==0.8.1', 'trimesh==4.6.4'])
BL = Path('/tmp/blender-4.5.18-linux-x64/blender')
if not BL.exists():
    jalankan('curl -sSfL -o /tmp/b.tar.xz https://download.blender.org/release/Blender4.5/blender-4.5.18-linux-x64.tar.xz && tar -xJf /tmp/b.tar.xz -C /tmp && rm /tmp/b.tar.xz')
jalankan('(apt-get update -qq && apt-get install -y -qq libxi6 libxkbcommon0 libxxf86vm1 libxfixes3 libxrender1 libsm6 libgl1 libegl1) > /tmp/apt.log 2>&1; tail -2 /tmp/apt.log')
jalankan([str(BL), '--version'])''')
md('## 3. Siapkan gambar dan ukuran tulang')
py((D / 'siapkan.py').read_text(encoding='utf8') + f'''

from PIL import Image
from IPython.display import display
GAMBAR = {json.dumps(GB)}
TULANG = json.loads({json.dumps(js.strip())})
NAMA, TINGGI = {NAMA!r}, {TINGGI}
TOPENG, KOTAK = {{}}, {{}}
for n, b in GAMBAR.items():
    R = np.array(Image.open(io.BytesIO(base64.b64decode(b))).convert('RGB')); A = orang(R); TOPENG[n], KOTAK[n] = A, kotak(A)
    Image.fromarray(lebarkan(R, A)).save(K / f'{{n}}.png')
    if n == 'depan':  # TripoSG: tokoh di tengah kotak putih
        y, x = np.where(A); P = R.copy(); P[~A] = 255; P = P[y.min():y.max() + 1, x.min():x.max() + 1]; s = int(max(P.shape[:2]) * 1.2); C = np.full((s, s, 3), 255, np.uint8)
        C[(s - P.shape[0]) // 2:][:P.shape[0], (s - P.shape[1]) // 2:][:, :P.shape[1]] = P; Image.fromarray(C).resize((1024, 1024), Image.LANCZOS).save(K / 'masukan.png')
(K / 'tulang.json').write_text(json.dumps(dict(nama=NAMA, tinggi=TINGGI, tulang=TULANG))); (K / 'kotak.json').write_text(json.dumps(KOTAK))
display(Image.open(K / 'masukan.png').resize((320, 320)))''')
md('## 4. Buat bentuk 3D\nTiga percobaan dibuat, lalu yang paling cocok dengan gambar depan dan samping dipilih otomatis. Untuk mencoba bentuk lain, ganti angka di `BIBIT`.')
py("BIBIT = [42, 7, 2026]\nPath('buat_mesh.py').write_text(" + repr((D / 'buat_mesh.py').read_text(encoding='utf8')) + ''')
jalankan([sys.executable, 'buat_mesh.py', str(K), *map(str, BIBIT)], env={**os.environ, 'PYTHONPATH': LIB})
terbaik = None
for b in BIBIT:
    d = np.load(K / f'mesh-{b}.npz'); W, k, nilai = luruskan(d['V'], d['F'], TOPENG['depan'], TOPENG['kiri'], TINGGI); print(f'Bibit {b}: cocok {max(nilai):.0%}')
    if terbaik is None or max(nilai) > terbaik[0]: terbaik = (max(nilai), b, W, d['F'])
np.savez(K / 'mesh.npz', V=terbaik[2], F=terbaik[3]); print('Dipakai: bibit', terbaik[1])''')
md('## 5. Warna, tulang, dan bobot di Blender')
py("Path('bobot.py').write_text(" + repr((D / 'bobot.py').read_text(encoding='utf8')) + ")\nPath('rig_blender.py').write_text(" + repr((D / 'rig_blender.py').read_text(encoding='utf8')) + ''')
jalankan([str(BL), '-b', '--python-exit-code', '1', '--python', str(KERJA / 'rig_blender.py'), '--', str(K)])''')
md('## 6. Lihat hasil dan ambil filenya')
py('''fs = sorted(K.glob('lihat-*.png')); L = Image.new('RGB', (300 * len(fs), 450))
for i, f in enumerate(fs): L.paste(Image.open(f).convert('RGB').resize((300, 450)), (300 * i, 0))
display(L)
Z = Path('/tmp/zip'); shutil.rmtree(Z, ignore_errors=True); Z.mkdir()
for f in [*fs, *K.glob(f'{NAMA}-AI.*'), K / f'{NAMA}_warna.png']: shutil.copy(f, Z)
shutil.make_archive(str(KERJA / f'{NAMA}-AI'), 'zip', Z); shutil.rmtree('TripoSG', ignore_errors=True); print(f'Selesai. Hasilnya: {KERJA}/{NAMA}-AI.zip')''')
nb = {'cells': sel, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}, 'language_info': {'name': 'python'}, 'accelerator': 'GPU', 'colab': {'name': f'{NAMA}-3D.ipynb', 'provenance': [], 'gpuType': 'T4'}, 'kaggle': {'accelerator': 'nvidiaTeslaT4', 'isInternetEnabled': True, 'isGpuEnabled': True, 'language': 'python', 'sourceType': 'notebook'}}, 'nbformat': 4, 'nbformat_minor': 4}
o = D / f'{NAMA}-3D.ipynb'; o.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding='utf8'); print(o, round(o.stat().st_size / 1024), 'KB'); assert '/kaggle/working/' not in o.read_text(encoding='utf8').replace("Path('/kaggle/working')", '')
for i, c in enumerate(sel):
    if c['cell_type'] == 'code': compile(''.join(c['source']), f'sel-{i}', 'exec')
for f in ('buat_mesh.py', 'bobot.py', 'rig_blender.py'): compile((D / f).read_text(encoding='utf8'), f, 'exec')
print('Semua sel lolos pemeriksaan tulisan kode')
