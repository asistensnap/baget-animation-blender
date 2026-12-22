"""Penampil 3D di Colab atau Kaggle. Jalankan: exec(open('lihat.py').read())"""
import base64
from pathlib import Path
from IPython.display import HTML, display
_b = base64.b64encode(next(Path('hasil').glob('*-AI.glb')).read_bytes()).decode()
display(HTML('''<div id="bt" style="position:relative;width:100%;height:660px;background:#d9d2c7;border-radius:12px;overflow:hidden;font-family:sans-serif">
<div id="tb" style="position:absolute;left:12px;top:12px;display:flex;flex-wrap:wrap;gap:8px;z-index:2"></div>
<div id="ket" style="position:absolute;left:14px;bottom:12px;color:#4a4038;font-size:14px">Memuat model...</div></div>
<script>(async () => {
const el = document.getElementById('bt'), ket = document.getElementById('ket');
try {
  const T = await import('https://esm.sh/three@0.170.0'), { GLTFLoader } = await import('https://esm.sh/three@0.170.0/examples/jsm/loaders/GLTFLoader.js'), { OrbitControls } = await import('https://esm.sh/three@0.170.0/examples/jsm/controls/OrbitControls.js');
  const r = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); r.setPixelRatio(Math.min(devicePixelRatio, 1.5)); r.shadowMap.enabled = true; el.appendChild(r.domElement);
  const s = new T.Scene(), k = new T.PerspectiveCamera(30, 1, 0.05, 50), o = new OrbitControls(k, r.domElement); k.position.set(0.9, 1.15, 3.7); o.target.set(0, 0.82, 0); o.enableDamping = true;
  s.add(new T.HemisphereLight('#ffffff', '#b8a690', 1.9)); const m = new T.DirectionalLight('#fff4e2', 2); m.position.set(1.5, 3, 2.5); m.castShadow = true; m.shadow.mapSize.set(1024, 1024); Object.assign(m.shadow.camera, { left: -1.5, right: 1.5, top: 2, bottom: -1 }); m.shadow.bias = -0.0005; m.shadow.normalBias = 0.02; s.add(m);
  const l = new T.Mesh(new T.CircleGeometry(1.6, 48), new T.ShadowMaterial({ opacity: 0.25 })); l.rotation.x = -Math.PI / 2; l.receiveShadow = true; s.add(l);
  const data = Uint8Array.from(atob('ISI_GLB'), (c) => c.charCodeAt(0)), g = await new GLTFLoader().parseAsync(data.buffer, ''); s.add(g.scene); g.scene.updateMatrixWorld(true);
  const B = {}; let segitiga = 0; g.scene.traverse((n) => { if (n.isBone) B[n.name] = { n, q0: n.quaternion.clone(), w: n.getWorldQuaternion(new T.Quaternion()) }; if (n.isMesh) { n.castShadow = n.receiveShadow = true; n.frustumCulled = false; segitiga += (n.geometry.index || n.geometry.attributes.position).count / 3; } });
  const tulang = new T.SkeletonHelper(g.scene); tulang.visible = false; s.add(tulang);
  const S = { X: new T.Vector3(1, 0, 0), Y: new T.Vector3(0, 0, -1), Z: new T.Vector3(0, 1, 0) }, sn = Math.sin;
  const G = {
    'Diam': (t) => [['chest', 'X', 1.2 * sn(t * 2)], ['head', 'Z', 5 * sn(t * 0.7)]],
    'Jalan': (t) => { const a = sn(t * 4.6), b = Math.max(0, sn(t * 4.6 + 1.2)), c = Math.max(0, -sn(t * 4.6 + 1.2)); return [['upper_arm_L', 'X', 24 * a], ['upper_arm_R', 'X', -24 * a], ['forearm_L', 'X', -14], ['forearm_R', 'X', -14], ['thigh_L', 'X', -17 * a], ['thigh_R', 'X', 17 * a], ['shin_L', 'X', 16 * c], ['shin_R', 'X', 16 * b], ['chest', 'Z', 5 * a], ['head', 'Z', -3 * a]]; },
    'Rentang tangan': (t) => [['upper_arm_L', 'Y', -72 + 5 * sn(t * 3)], ['upper_arm_R', 'Y', 72 - 5 * sn(t * 3)]],
    'Ngomel': (t) => [['upper_arm_R', 'X', -62 + 9 * sn(t * 7)], ['forearm_R', 'X', -24 + 8 * sn(t * 7)], ['upper_arm_L', 'Y', -30], ['forearm_L', 'Y', 75], ['chest', 'X', 6], ['head', 'X', 4 + 3 * sn(t * 7)], ['head', 'Z', 8 * sn(t * 2.3)]] };
  let mode = 'Diam', putar = false; const tb = document.getElementById('tb'), tombol = {};
  const buat = (nama, f) => { const b = document.createElement('button'); b.textContent = nama; b.style.cssText = 'padding:9px 14px;border:0;border-radius:9px;background:#fff;color:#3b322b;font-size:14px;cursor:pointer'; b.onclick = f; tb.appendChild(b); tombol[nama] = b; };
  const warnai = () => { for (const n in tombol) { const on = n === mode || (n === 'Lihat tulang' && tulang.visible) || (n === 'Putar otomatis' && putar); tombol[n].style.background = on ? '#6d7a3a' : '#fff'; tombol[n].style.color = on ? '#fff' : '#3b322b'; } };
  for (const n in G) buat(n, () => { mode = n; warnai(); });
  buat('Lihat tulang', () => { tulang.visible = !tulang.visible; warnai(); }); buat('Putar otomatis', () => { putar = o.autoRotate = !putar; warnai(); }); buat('Wajah', () => { k.position.set(0.35, 1.36, 1.35); o.target.set(0, 1.32, 0); }); buat('Seluruh badan', () => { k.position.set(0.9, 1.15, 3.7); o.target.set(0, 0.82, 0); }); warnai();
  const jam = new T.Clock(); let t = 0; const q = new T.Quaternion(), e = new T.Quaternion();
  const ukur = () => { const w = el.clientWidth, h = el.clientHeight; r.setSize(w, h); k.aspect = w / h; k.updateProjectionMatrix(); }; ukur(); addEventListener('resize', ukur);
  r.setAnimationLoop(() => { const d = Math.min(0.1, jam.getDelta()); t += d; const P = {}; for (const [n, a, v] of G[mode](t)) { e.setFromAxisAngle(S[a], v * Math.PI / 180); P[n] = P[n] ? P[n].multiply(e) : e.clone(); }
    for (const n in B) { const b = B[n]; q.copy(b.q0); if (P[n]) q.multiply(b.w.clone().invert().multiply(P[n]).multiply(b.w)); b.n.quaternion.slerp(q, 1 - Math.exp(-9 * d)); } o.update(); r.render(s, k); });
  ket.textContent = `Seret untuk memutar, gulir untuk mendekat. ${Object.keys(B).length} tulang, ${Math.round(segitiga).toLocaleString('id')} segitiga.`;
} catch (x) { ket.textContent = 'Gagal memuat: ' + x.message; } })()</script>'''.replace('ISI_GLB', _b)))
