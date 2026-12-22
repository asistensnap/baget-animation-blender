import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFExporter } from 'three/examples/jsm/exporters/GLTFExporter.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { buatBuYati, EKSPRESI } from './bu-yati.js';
import { GERAK, siapkan, terapkan, klip, tutupMata } from './gerak.js';
const $ = (s) => document.querySelector(s), layar = $('#layar');
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setPixelRatio(Math.min(devicePixelRatio, 1.5)); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.05; layar.append(R.domElement);
const adegan = new THREE.Scene(); adegan.background = new THREE.Color('#e9e2d6'); const pm = new THREE.PMREMGenerator(R); adegan.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; adegan.environmentIntensity = 0.42;
const kam = new THREE.PerspectiveCamera(28, 1, 0.05, 30), orbit = new OrbitControls(kam, R.domElement); orbit.enableDamping = true; orbit.minDistance = 0.5; orbit.maxDistance = 8; orbit.maxPolarAngle = 1.62;
adegan.add(new THREE.HemisphereLight('#fffaf2', '#b5a294', 1.0));
const utama = new THREE.DirectionalLight('#fff6ea', 2.2); utama.position.set(1.6, 2.9, 2.6); utama.castShadow = true; utama.shadow.mapSize.set(1536, 1536); Object.assign(utama.shadow.camera, { left: -1.1, right: 1.1, top: 1.9, bottom: -0.5, near: 0.5, far: 8 }); utama.shadow.normalBias = 0.012; utama.shadow.bias = -0.0004; utama.shadow.radius = 4; adegan.add(utama);
const tepi = new THREE.DirectionalLight('#ffe0bd', 1.3); tepi.position.set(-2, 2.2, -2.6); adegan.add(tepi);
const lantai = new THREE.Mesh(new THREE.CircleGeometry(6, 48), new THREE.ShadowMaterial({ color: '#5a4030', opacity: 0.28 })); lantai.rotation.x = -Math.PI / 2; lantai.receiveShadow = true; adegan.add(lantai);

const bu = buatBuYati(); let rig = siapkan(bu.grup), aktif = bu.grup; adegan.add(bu.grup);
let kerangka = null; const pasangKerangka = (on) => { if (kerangka) { adegan.remove(kerangka); kerangka.dispose(); kerangka = null; } if (on) { kerangka = new THREE.SkeletonHelper(aktif); kerangka.material.depthTest = false; adegan.add(kerangka); } };
const st = { gerak: 'Diam', main: true, waktu: 0, ekspresi: null, vokal: null, pose: {}, tulang: 'head', kedip: false };
const arah = { Depan: [0, 0.83, 4.0, 0.8], 'Tiga perempat': [2.3, 1.05, 3.3, 0.8], Samping: [-4.0, 0.83, 0, 0.8], Belakang: [0, 0.9, -4.0, 0.8], Wajah: [0.0, 1.33, 1.35, 1.31] };
const lihat = (n) => { const [x, y, z, t] = arah[n]; kam.position.set(x, y, z); orbit.target.set(0, t, 0); orbit.update(); };
function gambarPose() {
  const p = GERAK[st.gerak].f(st.waktu % GERAK[st.gerak].lama);
  if (st.ekspresi) { for (const e of EKSPRESI) delete p.m[e]; if (st.ekspresi !== 'marah') p.m[st.ekspresi] = Object.keys(p.m).some((k) => k.length === 1 && p.m[k] > 0.05) ? 0.45 : 1; }
  if (st.vokal) { for (const k of ['A', 'I', 'U', 'E', 'O']) delete p.m[k]; if (typeof st.vokal === 'string') p.m[st.vokal] = 1; else Object.assign(p.m, st.vokal); }
  if (st.kedip) tutupMata(p.t, 1); terapkan(rig, p, st.pose);
}
// ---------- Panel
const tombol = (wadah, daftar, klik, nyala) => { const el = $(wadah); for (const [n, isi] of daftar) { const b = document.createElement('button'); b.type = 'button'; b.textContent = isi; b.dataset.n = n; b.onclick = () => { klik(n); segar(); }; el.append(b); } const segar = () => { for (const b of el.children) b.setAttribute('aria-pressed', String(nyala(b.dataset.n))); }; segar(); return segar; };
const namaG = { Diam: 'Diam', Jalan: 'Jalan', Ngomel: 'Ngomel', Kaget: 'Kaget', Senang: 'Melambai' };
tombol('#gerak', Object.keys(GERAK).map((g) => [g, namaG[g]]), (g) => { st.gerak = g; st.waktu = 0; }, (g) => g === st.gerak);
tombol('#wajah', [['marah', 'Marah'], ['netral', 'Netral'], ['senyum', 'Senyum'], ['kaget', 'Kaget'], ['sedih', 'Sedih']], (e) => { st.ekspresi = st.ekspresi === e ? null : e; }, (e) => e === st.ekspresi);
tombol('#vokal', ['A', 'I', 'U', 'E', 'O'].map((x) => [x, x]), (x) => { st.vokal = st.vokal === x ? null : x; }, (x) => x === st.vokal);
tombol('#kamera', Object.keys(arah).map((x) => [x, x]), lihat, () => false);
$('#main').onclick = () => { st.main = !st.main; $('#main').textContent = st.main ? 'Jeda' : 'Putar'; };
$('#kerangka').onchange = (e) => pasangKerangka(e.target.checked);
$('#plester').onchange = (e) => { for (const [n, m] of Object.entries(bu.meshes)) if (n.startsWith('Plester')) m.visible = e.target.checked; };
const pilih = $('#tulang'), NAMA = { root: 'Seluruh badan', hips: 'Pinggul', spine: 'Perut', chest: 'Dada', neck: 'Leher', head: 'Kepala', eye: 'Mata', lid_up: 'Kelopak atas', lid_dn: 'Kelopak bawah', shoulder: 'Bahu', upper_arm: 'Lengan atas', forearm: 'Lengan bawah', hand: 'Tangan', index: 'Telunjuk', middle: 'Jari tengah', ring: 'Jari manis', pinky: 'Kelingking', thumb: 'Jempol', thigh: 'Paha', shin: 'Betis', foot: 'Kaki' };
const label = (n) => { const m = n.match(/^(.*?)(?:_([12]))?(?:_([LR]))?$/), a = NAMA[m[1]] || m[1]; return a + (m[2] ? ` ruas ${m[2]}` : '') + (m[3] ? (m[3] === 'L' ? ' kiri' : ' kanan') : ''); };
const isiTulang = () => { pilih.replaceChildren(...Object.keys(rig.tulang).map((n) => new Option(label(n), n))); pilih.value = rig.tulang[st.tulang] ? st.tulang : Object.keys(rig.tulang)[0]; st.tulang = pilih.value; geserKe(); };
const geser = ['x', 'y', 'z'].map((a) => $(`#r${a}`)), geserKe = () => { const p = st.pose[st.tulang] || [0, 0, 0]; geser.forEach((g, i) => { g.value = Math.round(p[i] * 180 / Math.PI); g.nextElementSibling.textContent = `${g.value}°`; }); };
pilih.onchange = () => { st.tulang = pilih.value; geserKe(); }; geser.forEach((g) => { g.oninput = () => { st.pose[st.tulang] = geser.map((q) => q.value * Math.PI / 180); geserKe(); }; }); $('#ulang').onclick = () => { st.pose = {}; geserKe(); };
// ---------- Suara: mulut mengikuti rekaman
let suara = null; $('#suara').onchange = (e) => { const f = e.target.files[0]; if (!f) return; const a = $('#putar'); a.src = URL.createObjectURL(f); a.hidden = false; if (!suara) { const c = new AudioContext(), an = c.createAnalyser(); an.fftSize = 1024; an.smoothingTimeConstant = 0.35; c.createMediaElementSource(a).connect(an); an.connect(c.destination); suara = { c, an, d: new Uint8Array(an.frequencyBinCount), w: new Float32Array(an.fftSize), m: {} }; } suara.c.resume(); a.play(); };
function ikutSuara() { const a = $('#putar'); if (!suara) return; if (a.paused) { if (typeof st.vokal === 'object') st.vokal = null; return; } suara.an.getFloatTimeDomainData(suara.w); suara.an.getByteFrequencyData(suara.d); let s = 0; for (const x of suara.w) s += x * x; const keras = Math.min(1, Math.max(0, Math.sqrt(s / suara.w.length) * 7 - 0.08)), hz = suara.c.sampleRate / suara.an.fftSize, pita = (p, q) => { let t = 0, n = 0; for (let i = Math.ceil(p / hz); i < q / hz; i++) { t += suara.d[i]; n++; } return t / n; };
  const r = pita(250, 600), t = pita(650, 1200), g = pita(1700, 3000), v = r > t * 1.25 ? (g > r * 0.62 ? 'I' : 'U') : t > g * 1.5 ? (t > r * 1.05 ? 'A' : 'O') : g > t * 0.95 ? 'E' : 'A'; for (const k of ['A', 'I', 'U', 'E', 'O']) suara.m[k] = (suara.m[k] || 0) * 0.55 + (k === v ? keras : 0) * 0.45 * 1.5; st.vokal = { ...suara.m }; }
// ---------- GLB
// Semua bagian memakai satu rangka, dan setiap mesh diberi nama, supaya rapi di Blender.
function satuRangka(h) { const v = new DataView(h), n = v.getUint32(12, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(h, 20, n))); for (const o of J.nodes) if (o.skin !== undefined) { o.skin = 0; J.meshes[o.mesh].name = o.name; } J.skins.length = 1; J.skins[0].name = 'Rig_Bu_Yati'; let t = new TextEncoder().encode(JSON.stringify(J)); const L = Math.ceil(t.length / 4) * 4, sisa = new Uint8Array(h, 20 + n), out = new Uint8Array(20 + L + sisa.length), w = new DataView(out.buffer); out.fill(32, 20, 20 + L); out.set(t, 20); out.set(sisa, 20 + L); w.setUint32(0, 0x46546C67, true); w.setUint32(4, 2, true); w.setUint32(8, out.length, true); w.setUint32(12, L, true); w.setUint32(16, 0x4E4F534A, true); return out.buffer; }
const asli = rig; // rig buatan Three.js, tetap dipakai untuk ekspor walau model lain sedang dibuka
const buatGLB = async () => { for (const m of Object.values(bu.meshes)) m.visible = true; const an = Object.keys(GERAK).map((g) => klip(asli, g)); bu.grup.updateMatrixWorld(true); const h = await new GLTFExporter().parseAsync(bu.grup, { binary: true, animations: an, onlyVisible: false }); $('#plester').onchange({ target: $('#plester') }); return satuRangka(h); };
$('#simpan').onclick = async () => { const h = await buatGLB(), a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([h], { type: 'model/gltf-binary' })); a.download = 'Bu-Yati.glb'; a.click(); };
async function muatGLB(buf) { const g = await new GLTFLoader().parseAsync(buf, ''); const akar = g.scene; akar.updateMatrixWorld(true); let ada = false; akar.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } if (o.isBone) ada = true; }); adegan.remove(aktif); aktif = akar; adegan.add(akar); rig = siapkan(akar); st.pose = {}; if (ada) isiTulang(); pasangKerangka($('#kerangka').checked); $('#info').textContent = ada ? `Model dimuat: ${Object.keys(rig.tulang).length} tulang.` : 'Model dimuat, tapi belum punya tulang.'; return { tulang: Object.keys(rig.tulang).length, morf: rig.mesh.length, klip: g.animations.map((a) => a.name) }; }
$('#muat').onchange = async (e) => { try { await muatGLB(await e.target.files[0].arrayBuffer()); } catch (x) { $('#info').textContent = `File tidak bisa dibuka: ${x.message}`; } };
// ---------- Putaran gambar
const ukur = () => { const w = layar.clientWidth, h = layar.clientHeight; R.setSize(w, h); kam.aspect = w / h; kam.fov = w / h < 0.62 ? 40 : 28; kam.updateProjectionMatrix(); }; new ResizeObserver(ukur).observe(layar); ukur(); lihat('Tiga perempat'); isiTulang();
let t0 = performance.now(), otomatis = true; function putaran(t) { const d = Math.min(0.1, (t - t0) / 1000); t0 = t; if (otomatis) { if (st.main) st.waktu += d; ikutSuara(); gambarPose(); orbit.update(); R.render(adegan, kam); } requestAnimationFrame(putaran); } requestAnimationFrame(putaran);
window.uji = { st, arah, tulang: () => Object.keys(rig.tulang).length, info: () => { let s = 0; adegan.traverse((o) => { if (o.isMesh) s += o.geometry.index ? o.geometry.index.count / 3 : 0; }); return { segitiga: s, mesh: Object.keys(bu.meshes).length, gambar: R.info.render.calls }; }, foto: (o) => { otomatis = false; Object.assign(st, { ekspresi: null, vokal: null, kedip: false, gerak: 'Diam', waktu: 0, pose: {} }, o); if (o.kam) lihat(o.kam); if (o.posisi) { kam.position.set(...o.posisi); orbit.target.set(...o.target); orbit.update(); } gambarPose(); R.render(adegan, kam); return true; }, glb: async () => { const h = new Uint8Array(await buatGLB()); let s = ''; for (let i = 0; i < h.length; i += 32768) s += String.fromCharCode(...h.subarray(i, i + 32768)); return btoa(s); }, muat: async (b) => muatGLB(Uint8Array.from(atob(b), (c) => c.charCodeAt(0)).buffer) };
