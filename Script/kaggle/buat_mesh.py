"""python buat_mesh.py folder_kerja  -> mesh-<seed>.npz dari TripoSG (MIT)."""
import os, sys, types
os.environ.update(USE_TF='0', USE_FLAX='0'); sys.path.insert(0, 'TripoSG')
diso = types.ModuleType('diso'); diso.DiffDMC = None; sys.modules['diso'] = diso  # hanya untuk dekoder cepat, tidak dipakai di sini
import numpy as np, torch
from pathlib import Path
from PIL import Image
from huggingface_hub import snapshot_download
from triposg.pipelines.pipeline_triposg import TripoSGPipeline
K = Path(sys.argv[1]); BIBIT = [int(x) for x in sys.argv[2:]] or [42]
pipa = TripoSGPipeline.from_pretrained(snapshot_download('VAST-AI/TripoSG', local_dir='/tmp/TripoSG-model')).to('cuda', torch.float16)
g = Image.open(K / 'masukan.png').convert('RGB')
for b in BIBIT:
    with torch.no_grad(): m = pipa(image=g, generator=torch.Generator(device='cuda').manual_seed(b), num_inference_steps=50, guidance_scale=7.0, use_flash_decoder=False).meshes[0]
    np.savez(K / f'mesh-{b}.npz', V=np.asarray(m.vertices, np.float32), F=np.asarray(m.faces, np.int32)); print('Mesh', b, len(m.vertices), 'titik,', len(m.faces), 'muka', flush=True); torch.cuda.empty_cache()
