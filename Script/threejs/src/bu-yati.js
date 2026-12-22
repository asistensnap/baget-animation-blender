// Bu Yati: bentuk mengikuti ukuran gambar referensi (1 piksel gambar besar = 1 mm). Satuan meter, menghadap +Z, sisi _L di +X.
import * as THREE from 'three';
import { clamp, smooth, lerp, gauss, spow, kurva, grid, tabung, bola } from './alat.js';
import { kainBunga, kainRok, helaiRambut, bolaMata, kanvas, acak } from './kain.js';

const MY = 1.322; // tinggi garis mata
// ---------- Tulang: [nama, induk, x, y, z]. Nama sama dipakai notebook Kaggle dan Blender.
const PUSAT = [['root', null, 0, 0, 0], ['hips', 'root', 0, 0.62, 0], ['spine', 'hips', 0, 0.8, -0.01], ['chest', 'spine', 0, 0.98, -0.02], ['neck', 'chest', 0, 1.14, -0.04], ['head', 'neck', 0, 1.21, -0.03]];
const SISI = [['eye', 'head', 0.0555, MY, 0.101], ['lid_up', 'head', 0.0555, MY, 0.101], ['lid_dn', 'head', 0.0555, MY, 0.101], ['shoulder', 'chest', 0.07, 1.12, -0.045], ['upper_arm', 'shoulder', 0.19, 1.08, -0.055], ['forearm', 'upper_arm', 0.283, 0.82, -0.035], ['hand', 'forearm', 0.299, 0.685, 0.005],
  ['index_1', 'hand', 0.303, 0.598, 0.058], ['index_2', 'index_1', 0.301, 0.562, 0.064], ['middle_1', 'hand', 0.305, 0.592, 0.034], ['middle_2', 'middle_1', 0.303, 0.553, 0.038], ['ring_1', 'hand', 0.305, 0.594, 0.010], ['ring_2', 'ring_1', 0.303, 0.558, 0.012], ['pinky_1', 'hand', 0.303, 0.602, -0.013], ['pinky_2', 'pinky_1', 0.301, 0.572, -0.013], ['thumb_1', 'hand', 0.285, 0.655, 0.045], ['thumb_2', 'thumb_1', 0.268, 0.618, 0.066],
  ['thigh', 'hips', 0.115, 0.58, -0.01], ['shin', 'thigh', 0.12, 0.32, -0.025], ['foot', 'shin', 0.122, 0.085, -0.045]];
export const TULANG = [...PUSAT, ...['L', 'R'].flatMap((s) => SISI.map(([n, p, x, y, z]) => [`${n}_${s}`, PUSAT.some((b) => b[0] === p) ? p : `${p}_${s}`, s === 'L' ? x : -x, y, z]))];

// ---------- Kepala: [Y, setengah lebar, depan z, belakang z] relatif garis mata
const kepala = kurva([[0.162, 0.02, 0.0, -0.05], [0.153, 0.055, 0.06, -0.1], [0.138, 0.088, 0.1, -0.128], [0.12, 0.110, 0.130, -0.145], [0.09, 0.126, 0.142, -0.16], [0.056, 0.132, 0.150, -0.165], [0.025, 0.135, 0.153, -0.165], [0, 0.137, 0.149, -0.162], [-0.03, 0.139, 0.148, -0.14], [-0.06, 0.139, 0.149, -0.125], [-0.085, 0.135, 0.150, -0.115], [-0.11, 0.127, 0.149, -0.112], [-0.13, 0.119, 0.142, -0.114], [-0.15, 0.117, 0.125, -0.122], [-0.17, 0.127, 0.108, -0.14], [-0.19, 0.146, 0.11, -0.154], [-0.21, 0.158, 0.126, -0.166], [-0.24, 0.176, 0.153, -0.183], [-0.28, 0.184, 0.186, -0.192], [-0.33, 0.184, 0.196, -0.194]]);
const ZC = -0.02, NK = 2.25, MX = 0.0555, RM = 0.032;
function tonjolan(x, y) {
  const a = Math.abs(x); let b = 0;
  b += 0.030 * gauss(x, 0.0175) * gauss(y + 0.035, 0.016) + 0.013 * gauss(a - 0.0215, 0.0095) * gauss(y + 0.041, 0.0105) + 0.012 * gauss(x, 0.013) * gauss(y + 0.012, 0.022); // hidung
  b += 0.007 * gauss(a - 0.05, 0.034) * gauss(y - 0.028, 0.013) - 0.004 * gauss(x, 0.008) * gauss(y - 0.03, 0.02);
  b -= 0.030 * gauss(a - MX, 0.027) * gauss(y, 0.0195);
  b += 0.012 * gauss(a - 0.083, 0.034) * gauss(y + 0.056, 0.03) + 0.007 * gauss(x, 0.04) * gauss(y + 0.085, 0.022) + 0.009 * gauss(x, 0.032) * gauss(y + 0.128, 0.014) - 0.006 * gauss(x, 0.032) * gauss(y + 0.108, 0.006);
  b -= 0.004 * gauss(a - (0.036 + (-0.045 - y) * 0.3), 0.005) * smooth(-0.105, -0.085, y) * (1 - smooth(-0.05, -0.038, y)); // garis senyum
  b += 0.004 * gauss(a - MX, 0.022) * gauss(y + 0.03, 0.007); // kantung mata
  return b;
}
export function mukaZ(x, y) { const [hw, zf] = kepala(y), q = Math.min(0.999, Math.abs(x) / hw); return ZC + (zf - ZC) * Math.pow(1 - Math.pow(q, NK), 1 / NK) + tonjolan(x, y); }
// Permukaan terdepan: kulit atau kelopak mata
function depanZ(x, y) { const dx = Math.abs(x) - MX, R = RM * 1.09, q = R * R - dx * dx - y * y; return Math.max(mukaZ(x, y), q > 0 ? 0.101 + Math.sqrt(q) : -1); }
const sudut = (u) => { const s = u * 2 - 1; return Math.PI * (0.52 * s + 0.48 * s * s * s); };
const barisY = kurva([[0, -0.33], [0.12, -0.2], [0.3, -0.12], [0.62, -0.01], [0.78, 0.055], [1, 0.162]]);
function titikKepala(u, v) {
  const y = barisY(v)[0], [hw, zf, zb] = kepala(y), th = sudut(u), s = Math.sin(th), c = Math.cos(th);
  const x = hw * spow(s, 2 / NK), z = ZC + (c > 0 ? zf - ZC : ZC - zb) * spow(c, 2 / NK);
  return [x, y, z + (c > 0 ? tonjolan(x, y) * smooth(0, 0.25, c) : 0)];
}
const garis = (x, y, p) => { let d = 1; for (let i = 0; i < p.length - 1; i++) { const [ax, ay] = p[i], [bx, by] = p[i + 1], t = clamp(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)); d = Math.min(d, Math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))); } return d; };
const KERUT = [[[[0.033, -0.047], [0.045, -0.068], [0.056, -0.1]], 0.0024, 0.42], [[[0.007, 0.014], [0.0085, 0.03], [0.006, 0.046]], 0.0017, 0.42], [[[0.03, -0.03], [0.055, -0.037], [0.083, -0.027]], 0.0018, 0.3], [[[0.088, -0.004], [0.106, -0.01]], 0.0013, 0.25], [[[0.088, 0.003], [0.107, 0.005]], 0.0013, 0.22], [[[0, 0.077], [0.03, 0.079], [0.055, 0.073]], 0.0013, 0.2], [[[0, 0.094], [0.035, 0.095]], 0.0012, 0.15]];
const teksturMuka = () => kanvas(1024, 1024, (g, w, h) => {
  const im = g.createImageData(w, h), r = acak(5), mix = (a, b, t) => { for (let q = 0; q < 3; q++) a[q] += (b[q] - a[q]) * t; };
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const [x, y, z] = titikKepala(i / (w - 1), 1 - j / (h - 1)), a = Math.abs(x), c = [226, 157, 114];
    if (z > 0) {
      mix(c, [214, 96, 74], 0.62 * gauss(a - 0.086, 0.034) * gauss(y + 0.048, 0.03)); mix(c, [214, 100, 76], 0.42 * gauss(x, 0.026) * gauss(y + 0.036, 0.016)); mix(c, [186, 108, 80], 0.42 * gauss(a - MX, 0.036) * gauss(y - 0.002, 0.024));
      mix(c, [240, 178, 134], 0.35 * gauss(x, 0.07) * gauss(y - 0.075, 0.03)); mix(c, [150, 70, 48], 0.75 * gauss(a - 0.0125, 0.0055) * gauss(y + 0.0535, 0.0032));
      if (y > -0.12 && y < 0.11) for (const [p, t, k] of KERUT) mix(c, [148, 78, 52], k * gauss(garis(a, y, p), t));
    }
    mix(c, [190, 118, 82], 0.4 * smooth(-0.13, -0.17, y) * (1 - smooth(-0.2, -0.24, y))); const n = (r() - 0.5) * 7; im.data.set([c[0] + n, c[1] + n, c[2] + n, 255], (j * w + i) * 4);
  }
  g.putImageData(im, 0, 0);
}, false);

// ---------- Badan: [y, setengah lebar, depan z, belakang z]
const badan = kurva([[0.53, 0.253, 0.243, -0.247], [0.555, 0.253, 0.243, -0.247], [0.64, 0.251, 0.247, -0.247], [0.74, 0.242, 0.246, -0.236], [0.81, 0.222, 0.232, -0.212], [0.87, 0.189, 0.2, -0.184], [0.94, 0.193, 0.21, -0.195], [1.0, 0.198, 0.211, -0.207], [1.06, 0.196, 0.187, -0.204], [1.11, 0.188, 0.146, -0.187], [1.15, 0.163, 0.113, -0.168], [1.18, 0.129, 0.1, -0.15], [1.21, 0.108, 0.092, -0.135]]);
function titikBadan(th, y, tebal = 0) { const [hw, zf, zb] = badan(y), s = Math.sin(th), c = Math.cos(th), n = 2.3; return [(hw + tebal) * spow(s, 2 / n), y, ((c > 0 ? zf : -zb) + tebal) * spow(c, 2 / n)]; }
const leher = kurva([[0, 1.052], [0.16, 1.066], [0.5, 1.094], [0.9, 1.122], [1.25, 1.166], [1.6, 1.187], [2.2, 1.196], [Math.PI, 1.2]]);
const kelim = (th, x, z) => 0.556 - 0.009 * Math.abs(Math.sin(th * 19)) + (z > 0 ? 0.05 * Math.max(0, 1 - Math.abs(x) / 0.013) : 0);
function bobotBadan(p) {
  const [x, y] = p, lengan = 0.4 * smooth(0.13, 0.2, Math.abs(x)) * smooth(0.98, 1.06, y), s = x > 0 ? 'L' : 'R', a = smooth(0.66, 0.86, y), b = smooth(0.88, 1.02, y);
  return [['hips', (1 - a) * (1 - lengan)], ['spine', a * (1 - b) * (1 - lengan)], ['chest', a * b * (1 - lengan)], [`upper_arm_${s}`, lengan]];
}
function bobotRok(p) { const [x, y] = p, k = 0.74 * smooth(0.6, 0.3, y), l = smooth(-0.21, 0.21, x), b = smooth(0.36, 0.24, y) * 0.12; return [['hips', 1 - k], ['thigh_L', k * l * (1 - b)], ['thigh_R', k * (1 - l) * (1 - b)], ['shin_L', k * l * b], ['shin_R', k * (1 - l) * b]]; }

// ---------- Mulut dan alis
const M0 = { w: 0.046, up: 0, dn: 0, sudut: -0.017, cy: -0.0845, maju: 0, gigi: 0, atas: 0.0062, bawah: 0.0105 };
export const MULUT = { A: { w: 0.037, up: 0.008, dn: 0.03, sudut: -0.003, gigi: 0.008 }, I: { w: 0.047, up: 0.006, dn: 0.009, sudut: 0.003, gigi: 0.012 }, U: { w: 0.015, up: 0.006, dn: 0.009, sudut: 0, maju: 0.011, bawah: 0.0095 }, E: { w: 0.043, up: 0.007, dn: 0.017, sudut: 0, gigi: 0.01 }, O: { w: 0.024, up: 0.012, dn: 0.024, sudut: 0, maju: 0.008 }, senyum: { w: 0.055, up: -0.002, dn: 0.015, sudut: 0.017, gigi: 0.014 }, kaget: { w: 0.024, up: 0.014, dn: 0.032, sudut: 0, gigi: 0.005 }, sedih: { w: 0.038, sudut: -0.02 }, netral: { w: 0.042, sudut: -0.002 } };
const bentukMulut = (n) => ({ ...M0, ...(MULUT[n] || {}) });
const lengkung = (s) => Math.sqrt(Math.max(0, 1 - s * s));
const atasM = (m, s) => m.cy + m.up * lengkung(s) + m.sudut * Math.pow(Math.abs(s), 2.2), bawahM = (m, s) => m.cy - m.dn * lengkung(s) + m.sudut * Math.pow(Math.abs(s), 2.2);
const zM = (m, x, y, o) => mukaZ(x, y) + o + m.maju * gauss(x, 0.03);
const bibir = (m, atas) => (u, v) => { const s = u * 2 - 1, t = atas ? m.atas : m.bawah, x = m.w * s * (1 + 0.05 * v), y0 = atas ? atasM(m, s) : bawahM(m, s), f = 0.25 + 0.75 * Math.pow(lengkung(s), 0.8), y = y0 + (atas ? 1 : -1) * (v * 1.15 - 0.15) * t * f; return [x, y + MY, zM(m, x, y, 0.0022 + 0.0062 * Math.sin(Math.PI * clamp(v, 0.0, 1)) * f - 0.003 * v * v)]; };
const rongga = (m) => (u, v) => { const s = (u * 2 - 1) * 0.99, x = m.w * s, y = lerp(atasM(m, s), bawahM(m, s), v); return [x, y + MY, zM(m, x, y, 0.0018)]; };
const gigi = (m) => (u, v) => { const s = (u * 2 - 1) * 0.86, x = m.w * s, a = atasM(m, s), g = Math.min(m.gigi, (a - bawahM(m, s)) * 0.55), y = a - g * v; return [x, y + MY, zM(m, x, y, 0.0026)]; };
const lidah = (m) => (u, v) => { const s = (u * 2 - 1) * 0.66, x = m.w * s, b = bawahM(m, s), g = Math.max(0, (atasM(m, s) - b) * 0.4 - 0.003), y = b + g * v * lengkung(u * 2 - 1); return [x, y + MY, zM(m, x, y, 0.0024)]; };
const ALIS = { dasar: [[0.0105, 0.0125], [0.04, 0.0235], [0.072, 0.0345], [0.099, 0.024]], netral: [[0.016, 0.029], [0.042, 0.037], [0.072, 0.039], [0.099, 0.027]], senyum: [[0.017, 0.033], [0.042, 0.043], [0.072, 0.044], [0.099, 0.03]], kaget: [[0.017, 0.049], [0.042, 0.062], [0.072, 0.061], [0.099, 0.043]], sedih: [[0.015, 0.048], [0.042, 0.043], [0.072, 0.032], [0.097, 0.017]] };
const alis = (n, sisi) => { const k = kurva(ALIS[n].map((p, i) => [i / 3, ...p])), T = kurva([[0, 0.0045], [0.25, 0.0066], [0.7, 0.0052], [1, 0.0008]]); return (u, v) => { const [x, y] = k(v), [x2, y2] = k(Math.min(1, v + 0.02)), [x1, y1] = k(Math.max(0, v - 0.02)), l = Math.hypot(x2 - x1, y2 - y1), t = T(v)[0], a = u * Math.PI * 2, q = Math.cos(a) * t, px = x - (y2 - y1) / l * q, py = y + (x2 - x1) / l * q; return [sisi * px, py + MY, depanZ(x, y) + 0.0035 + Math.sin(a) * 0.0042 * Math.min(1, t / 0.004)]; }; };
export const EKSPRESI = ['senyum', 'kaget', 'sedih', 'netral'];

// ---------- Rambut disanggul: helai ditarik dari garis rambut ke ikatan
const RC = [0, 0.06 + MY, -0.035], RR = [0.159, 0.146, 0.162], IKAT = new THREE.Vector3(0, 0.74, -0.67).normalize();
const GR = (() => { const kiri = [[0.03, 0.121, 0], [0.066, 0.107, 0], [0.094, 0.082, 0], [0.113, 0.052, 0], [0.126, 0.02, 0], [0.1395, -0.014, 0.018], [0.139, 0.012, -0.03], [0.139, 0.02, -0.07], [0.134, -0.03, -0.1], [0.106, -0.083, -0.092], [0.06, -0.097, -0.107]];
  const kanan = kiri.slice(1).map(([x, y, z]) => [-x, y, z]).reverse(), bagian = [[-0.004, 0.119, 0], [-0.034, 0.117, 0]]; const muka = (x, y) => mukaZ(x, y) + 0.001; return new THREE.CatmullRomCurve3([...kiri, [0, -0.1, -0.113], ...kanan, bagian[1], bagian[0]].map(([x, y, z]) => new THREE.Vector3(x, y + MY, z === 0 ? muka(x, y) : z)), true, 'centripetal'); })();
function titikRambut(u, v) {
  const h = GR.getPoint(u % 1), d0 = h.clone().sub(new THREE.Vector3(...RC)), r0 = d0.length(); d0.normalize(); const ang = Math.acos(clamp(d0.dot(IKAT), -1, 1)), t = v * 0.995, s = Math.sin(ang);
  const d = d0.clone().multiplyScalar(Math.sin((1 - t) * ang) / s).addScaledVector(IKAT, Math.sin(t * ang) / s).normalize(), rE = 1 / Math.sqrt((d.x / RR[0]) ** 2 + (d.y / (d.y < 0 ? 0.185 : RR[1])) ** 2 + (d.z / RR[2]) ** 2);
  const g = 0.0024 * Math.sin(u * Math.PI * 48 + 2 * Math.sin(u * Math.PI * 10)) + 0.002 * Math.sin(u * Math.PI * 22 + 1.3), beku = smooth(0, 0.16, v), r = lerp(r0 - 0.002, rE + g * smooth(0.02, 0.2, v) * (1 - 0.5 * v), Math.pow(beku, 0.5)) + 0.007 * smooth(0, 0.03, v) * (1 - smooth(0.05, 0.3, v));
  return [RC[0] + d.x * r, RC[1] + d.y * r, RC[2] + d.z * r];
}

export function buatBuYati() {
  const grup = new THREE.Group(); grup.name = 'Bu_Yati'; const tulang = {}, daftar = [], obj = {}, rest = {};
  for (const [n, p, x, y, z] of TULANG) { const b = new THREE.Bone(); b.name = n; tulang[n] = daftar.length; daftar.push(b); obj[n] = b; rest[n] = [x, y, z]; if (p) { obj[p].add(b); b.position.set(x - rest[p][0], y - rest[p][1], z - rest[p][2]); } else grup.add(b); }
  grup.updateMatrixWorld(true); const skeleton = new THREE.Skeleton(daftar), O = { tulang }, meshes = {};
  const mat = (o) => new THREE.MeshStandardMaterial({ roughness: 0.8, ...o });
  const kulit = mat({ color: '#e29d72', roughness: 0.58, name: 'Kulit' }), wajah = mat({ map: teksturMuka(), roughness: 0.55, name: 'Wajah' }), baju = mat({ map: kainBunga(), roughness: 0.92, side: THREE.DoubleSide, name: 'Baju' }), tepi = mat({ color: '#747a4b', roughness: 0.92, side: THREE.DoubleSide, name: 'Tepi_baju' }), sabuk = mat({ color: '#6a5049', roughness: 0.75, name: 'Sabuk' }), rok = mat({ map: kainRok(), roughness: 0.92, side: THREE.DoubleSide, name: 'Rok' }), rambut = mat({ map: helaiRambut(), roughness: 0.5, side: THREE.DoubleSide, name: 'Rambut' }), alisM = mat({ color: '#5b504b', roughness: 0.8, name: 'Alis' }), bibirM = mat({ color: '#c8775f', roughness: 0.5, name: 'Bibir' }), dalam = mat({ color: '#3a0f10', roughness: 0.9, name: 'Mulut_dalam' }), gigiM = mat({ color: '#f3ebdc', roughness: 0.35, name: 'Gigi' }), lidahM = mat({ color: '#b9504c', roughness: 0.6, name: 'Lidah' }), emas = mat({ color: '#e0a52c', metalness: 1, roughness: 0.25, name: 'Emas' }), sepatu = mat({ color: '#4b3027', roughness: 0.5, name: 'Sepatu' }), sol = mat({ color: '#35221c', roughness: 0.8, name: 'Sol' }), kancing = mat({ color: '#c8825e', roughness: 0.5, name: 'Kancing' }), mataM = new THREE.MeshStandardMaterial({ map: bolaMata(), roughness: 0.08, name: 'Mata' }), kelopak = mat({ color: '#cf8a63', roughness: 0.6, name: 'Kelopak' }), kilauM = new THREE.MeshBasicMaterial({ color: '#ffffff', name: 'Kilau' }), plesterM = mat({ color: '#ecd3ae', roughness: 0.85, name: 'Plester' }), bantal = mat({ color: '#dfc095', roughness: 0.9, name: 'Plester_kasa' });
  const tambah = (nama, geo, m, bayang = true) => { const s = new THREE.SkinnedMesh(geo, m); s.name = nama; s.castShadow = bayang; s.receiveShadow = true; s.frustumCulled = false; grup.add(s); s.bind(skeleton, new THREE.Matrix4()); if (geo.userData.morf) { s.morphTargetDictionary = Object.fromEntries(geo.userData.morf.map((k, i) => [k, i])); s.morphTargetInfluences = geo.userData.morf.map(() => 0); delete geo.userData.morf; } meshes[nama] = s; return s; };
  const kp = [['head', 1]];

  // Kepala, leher, dada
  const wK = (p) => { const y = p[1] - MY, h = smooth(-0.185, -0.125, y), n = smooth(-0.25, -0.19, y); return [['head', h], ['neck', (1 - h) * n], ['chest', (1 - h) * (1 - n)]]; };
  const dunia = (p) => [p[0], p[1] + MY, p[2]];
  const rahang = (dn, pipi) => (u, v) => { const [x, y, z] = titikKepala(u, v); if (z < 0.02) return dunia([x, y, z]); const k = smooth(-0.095, -0.12, y) * smooth(-0.19, -0.15, y) * gauss(x, 0.085), q = pipi * gauss(Math.abs(x) - 0.075, 0.03) * gauss(y + 0.045, 0.028); return dunia([x, y - dn * k + q * 0.5, z - dn * 0.15 * k + q * 0.6]); };
  tambah('Kepala', grid(128, 100, (u, v) => { const p = dunia(titikKepala(u, v)); return { p, w: wK(p) }; }, { ...O, morf: { A: rahang(0.016, 0), I: rahang(0.003, 0.004), U: rahang(0.004, -0.003), E: rahang(0.008, 0.002), O: rahang(0.013, -0.004), senyum: rahang(0.004, 0.011), kaget: rahang(0.018, -0.003), sedih: rahang(0, -0.002), netral: rahang(0, 0) } }), wajah);

  for (const [s, S] of [[1, 'L'], [-1, 'R']]) {
    const ex = s * MX, putar = (p, c, rx, rz) => { const v = new THREE.Vector3(p[0] - c[0], p[1] - c[1], p[2] - c[2]).applyEuler(new THREE.Euler(rx, 0, rz, 'ZXY')); return [v.x + c[0], v.y + c[1], v.z + c[2]]; }, C = [ex, MY, 0.101];
    // Mata: kutub bola menghadap depan supaya iris bulat
    tambah(`Mata_${S}`, grid(32, 24, (u, v) => { const a = u * Math.PI * 2, b = v * Math.PI; return { p: [C[0] + RM * Math.sin(b) * Math.cos(a), C[1] + RM * Math.sin(b) * Math.sin(a), C[2] + RM * Math.cos(b)], uv: [0.5, 1 - v], w: [[`eye_${S}`, 1]] }; }, O), mataM, false);
    tambah(`Kilau_${S}`, bola([ex + 0.0055, MY + 0.0062, C[2] + RM * 0.935], [0.0031, 0.0031, 0.0018], 10, 8, kp, O), kilauM, false);
    const lid = (atas, buka, miring, R) => grid(32, 14, (u, v) => { const a = (u - 0.5) * Math.PI, b = v * Math.PI * 0.75; // busur kelopak
      const r = R * (1 + 0.02 * Math.sin(Math.min(1, v * 6) * Math.PI)); let p = [C[0] + r * Math.sin(a), C[1] + (atas ? 1 : -1) * r * Math.cos(a) * Math.sin(b), C[2] + r * Math.cos(a) * Math.cos(b)]; return { p: putar(p, C, atas ? -buka : buka, s * miring), w: [[`lid_${atas ? 'up' : 'dn'}_${S}`, 1]] }; }, O);
    tambah(`Kelopak_atas_${S}`, lid(true, 0.36, 0.2, RM * 1.075), kelopak, false); tambah(`Kelopak_bawah_${S}`, lid(false, 0.42, 0.05, RM * 1.06), kelopak, false);
    tambah(`Alis_${S}`, grid(10, 26, (u, v) => ({ p: alis('dasar', s)(u, v), w: kp }), { ...O, morf: Object.fromEntries(EKSPRESI.map((e) => [e, alis(e, s)])) }), alisM, false);
    // Telinga dan anting
    tambah(`Telinga_${S}`, bola([s * 0.143, MY - 0.018, -0.047], [0.017, 0.046, 0.033], 32, 24, kp, O, (p, d) => { const q = Math.hypot(d[1], d[2]), luar = d[0] * s > 0 ? 1 : 0; const cekung = luar * (0.016 * gauss(q, 0.62) - 0.005 * gauss(q - 0.82, 0.16)) - luar * 0.006 * gauss(d[2] - 0.35, 0.25) * gauss(d[1] + 0.1, 0.3); const kecil = d[1] < 0 ? 1 - 0.32 * d[1] * d[1] : 1; return [p[0] - s * cekung + s * 0.03 * (0.45 - d[2] * 0.55), p[1], -0.047 + (p[2] + 0.047) * kecil]; }), kulit);
    tambah(`Anting_${S}`, grid(24, 10, (u, v) => { const a = u * Math.PI * 2, b = v * Math.PI * 2, R = 0.0165 + 0.0048 * Math.cos(b); return { p: [s * 0.157 + 0.0048 * Math.sin(b), MY - 0.078 + R * Math.sin(a), -0.042 + R * Math.cos(a)], w: kp }; }, O), emas);
    // Plester dahi
    const pl = (cx, cy, lw, lh, rot, o, m, n) => tambah(n, grid(8, 6, (u, v) => { const a = (u - 0.5) * lw, b = (v - 0.5) * lh, x = cx + a * Math.cos(rot) - b * Math.sin(rot), y = cy + a * Math.sin(rot) + b * Math.cos(rot); return { p: [s * x, y + MY, mukaZ(x, y) + o], w: kp }; }, { ...O, balik: 'depan' }), m, false);
    pl(0.07, 0.069, 0.058, 0.026, -0.42, 0.0016, plesterM, `Plester_${S}`); pl(0.07, 0.069, 0.022, 0.019, -0.42, 0.0026, bantal, `Plester_kasa_${S}`);

    // Lengan baju, lengan, tangan
    const wL = (p, v) => { const c = 1 - smooth(0, 0.42, v); return [['chest', c * 0.55], [`shoulder_${S}`, c * 0.45], [`upper_arm_${S}`, 1 - c]]; };
    tambah(`Lengan_baju_${S}`, tabung([[s * 0.115, 1.1, -0.045, 0.03, 0.07], [s * 0.15, 1.104, -0.05, 0.058, 0.092], [s * 0.196, 1.058, -0.055, 0.076, 0.097], [s * 0.232, 0.995, -0.057, 0.075, 0.09], [s * 0.255, 0.925, -0.058, 0.068, 0.084]], 48, 30, wL, { ...O, uv: (u, v, p) => [u * 0.75 + (s > 0 ? 0.13 : 0.57), p[1] / 0.725 + 0.31] }), baju);
    tambah(`Renda_lengan_${S}`, grid(96, 4, (u, v) => { const a = u * Math.PI * 2, t = 0.0035 * Math.sin(v * Math.PI); return { p: [s * 0.2555 + (0.0685 + t) * Math.cos(a), 0.932 - v * (0.012 + 0.009 * Math.abs(Math.sin(a * 7))) + s * Math.cos(a) * 0.022, -0.058 + (0.0845 + t) * Math.sin(a)], w: [[`upper_arm_${S}`, 1]] }; }, O), tepi);
    const wA = (p) => { const f = smooth(0.87, 0.77, p[1]), h = smooth(0.705, 0.665, p[1]); return [[`upper_arm_${S}`, 1 - f], [`forearm_${S}`, f * (1 - h)], [`hand_${S}`, f * h]]; };
    tambah(`Lengan_${S}`, tabung([[s * 0.215, 1.03, -0.056, 0.055, 0.07], [s * 0.252, 0.93, -0.055, 0.057, 0.071], [s * 0.279, 0.835, -0.04, 0.058, 0.073], [s * 0.291, 0.76, -0.02, 0.051, 0.063], [s * 0.298, 0.695, 0.003, 0.039, 0.047], [s * 0.3, 0.66, 0.013, 0.033, 0.046], [s * 0.301, 0.625, 0.02, 0.012, 0.02]], 36, 34, wA, O), kulit);
    tambah(`Telapak_${S}`, bola([s * 0.301, 0.633, 0.021], [0.031, 0.062, 0.056], 28, 20, (p) => { const j = 0.6 * smooth(0.605, 0.575, p[1]); return [[`hand_${S}`, 1 - j], [`middle_1_${S}`, j]]; }, O, (p, d) => [p[0] - s * 0.004 * gauss(Math.hypot(d[1], d[2]), 0.5) * (d[0] * s < 0 ? -1 : 0), p[1], p[2]]), kulit);
    const jari = (n, r, p3) => { const a = rest[`${n}_1_${S}`], b = rest[`${n}_2_${S}`], c = [s * p3[0], p3[1], p3[2]], aw = a.map((v, i) => v + (rest[`hand_${S}`][i] - v) * 0.22); const A = aw, k = kurva([[0, ...A], [0.3, ...a], [0.62, ...b], [1, ...c]]); return grid(14, 18, (u, v) => { const t = v, e = t > 0.86 ? lengkung((t - 0.86) / 0.14) : t < 0.05 ? 0.6 + t * 8 : 1, q = k(t), th = u * Math.PI * 2, dir = new THREE.Vector3(c[0] - a[0], c[1] - a[1], c[2] - a[2]).normalize(), X = new THREE.Vector3().crossVectors(dir, new THREE.Vector3(0, 0, 1)).normalize(), Z = new THREE.Vector3().crossVectors(X, dir), R = r * e * (1 - 0.18 * t) * (1 + 0.05 * gauss(t - 0.6, 0.08)); const j = smooth(0.52, 0.72, t), h = smooth(0.38, 0.2, t) * 0.75; return { p: [q[0] + (X.x * Math.cos(th) + Z.x * Math.sin(th)) * R, q[1] + (X.y * Math.cos(th) + Z.y * Math.sin(th)) * R, q[2] + (X.z * Math.cos(th) + Z.z * Math.sin(th)) * R], w: [[`hand_${S}`, h], [`${n}_1_${S}`, (1 - h) * (1 - j)], [`${n}_2_${S}`, (1 - h) * j]] }; }, O); };
    for (const [n, r, e] of [['index', 0.0145, [0.294, 0.522, 0.068]], ['middle', 0.015, [0.296, 0.508, 0.04]], ['ring', 0.0143, [0.296, 0.516, 0.013]], ['pinky', 0.0125, [0.295, 0.539, -0.014]], ['thumb', 0.0162, [0.257, 0.585, 0.078]]]) tambah(`Jari_${n}_${S}`, jari(n, r, e), kulit);

    // Kaki dan sepatu
    tambah(`Kaki_${S}`, tabung([[s * 0.115, 0.5, -0.01, 0.085, 0.095], [s * 0.118, 0.34, -0.02, 0.066, 0.075], [s * 0.12, 0.2, -0.035, 0.056, 0.064], [s * 0.121, 0.11, -0.045, 0.046, 0.053], [s * 0.122, 0.07, -0.045, 0.046, 0.055], [s * 0.122, 0.045, -0.045, 0.044, 0.055]], 28, 26, (p) => { const a = smooth(0.4, 0.26, p[1]), b = smooth(0.13, 0.07, p[1]); return [[`thigh_${S}`, 1 - a], [`shin_${S}`, a * (1 - b)], [`foot_${S}`, a * b]]; }, O), kulit);
    const fk = [[`foot_${S}`, 1]], arah = s * 0.2, F = [s * 0.128, 0, -0.045], pk = (x, y, z) => { const X = x * Math.cos(arah) + z * Math.sin(arah), Z = -x * Math.sin(arah) + z * Math.cos(arah); return [F[0] + X, y, F[2] + Z]; };
    const tinggi = kurva([[-0.09, 0.062], [-0.05, 0.078], [0.0, 0.074], [0.06, 0.072], [0.12, 0.055], [0.19, 0.036]]), lebar = kurva([[-0.09, 0.046], [0, 0.053], [0.09, 0.068], [0.19, 0.06]]), jejak = (a, g = 0) => { const c = Math.cos(a), sn = Math.sin(a), z = 0.05 + (0.14 + g) * spow(c, 0.8); return [(lebar(z)[0] + g) * spow(sn, 0.72), z]; };
    tambah(`Sepatu_${S}`, grid(44, 14, (u, v) => { const [x, z] = jejak(u * Math.PI * 2), b = v * Math.PI / 2, q = spow(Math.cos(b), 0.75), zz = 0.05 + (z - 0.05) * q; return { p: pk(x * q, 0.014 + tinggi(zz)[0] * spow(Math.sin(b), 0.85), zz), w: fk }; }, O), sepatu);
    tambah(`Punggung_kaki_${S}`, bola(pk(0, 0.07, 0.035), [0.041, 0.028, 0.062], 24, 16, fk, O), kulit);
    tambah(`Sol_${S}`, grid(44, 5, (u, v) => { const [x, z] = jejak(u * Math.PI * 2, 0.004), k = v < 0.7 ? 1 : (1 - v) / 0.3, y = v < 0.3 ? 0 : 0.017; const q = v === 0 ? 0 : k; return { p: pk(x * q, y, 0.05 + (z - 0.05) * q), w: fk }; }, O), sol);
  }

  // Mulut
  const nm = Object.keys(MULUT), morfM = (f) => Object.fromEntries(nm.map((n) => [n, f(bentukMulut(n))])), bagianM = (nama, f, nu, nv, m) => { const d = f(bentukMulut()); tambah(nama, grid(nu, nv, (u, v) => ({ p: d(u, v), w: kp }), { ...O, morf: morfM(f), balik: 'depan', normalMorf: nama.startsWith('Bibir') }), m, false).material.side = THREE.DoubleSide; };
  bagianM('Mulut_dalam', rongga, 28, 8, dalam); bagianM('Lidah', lidah, 16, 4, lidahM); bagianM('Gigi', gigi, 24, 3, gigiM); bagianM('Bibir_atas', (m) => bibir(m, true), 36, 8, bibirM); bagianM('Bibir_bawah', (m) => bibir(m, false), 36, 8, bibirM);

  // Rambut dan sanggul
  tambah('Rambut', grid(200, 34, (u, v) => ({ p: titikRambut(u, v), uv: [u * 3, v], w: kp }), O), rambut);
  const SB = new THREE.Vector3(0, 0.184 + MY, -0.146), kq = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0.62, -0.78).normalize());
  tambah('Sanggul', grid(140, 34, (u, v) => { const a = u * Math.PI * 2, b = v * Math.PI, r = (1 - 0.42 * gauss(b, 0.36)) * (1 + 0.016 * Math.sin(a * 23 + 3 * Math.sin(b * 2)) * Math.sin(b)), q = new THREE.Vector3(Math.sin(b + 0) * Math.cos(a + b * 0.35) * 0.106 * r, Math.cos(b) * 0.082 * r, Math.sin(b) * Math.sin(a + b * 0.35) * 0.091 * r).applyQuaternion(kq).add(SB); return { p: [q.x, q.y, q.z], uv: [u * 2, v], w: kp }; }, O), rambut);

  // Baju, kerah renda, belahan kancing, sabuk, rok
  tambah('Baju', grid(168, 46, (u, v) => { const th = (u * 2 - 1) * Math.PI, a = titikBadan(th, 0.556), y0 = kelim(th, a[0], a[2]), y1 = leher(Math.abs(th))[0], y = lerp(y0, y1, v), p = titikBadan(th, y); if (y > 0.89 && y < 1.1 && p[2] > 0) p[2] += 0.01 * gauss(Math.abs(p[0]) - 0.09, 0.055) * gauss(y - 0.985, 0.055); return { p, uv: [u * 2, y / 0.725], w: bobotBadan(p) }; }, O), baju);
  tambah('Kerah_renda', grid(192, 6, (u, v) => { const th = (u * 2 - 1) * Math.PI, y1 = leher(Math.abs(th))[0] + 0.004, L = 0.021 + 0.0085 * Math.abs(Math.sin(th * 11)), y = y1 - v * L; return { p: titikBadan(th, y, 0.0025 + 0.0045 * Math.sin(Math.min(1, v * 1.4) * Math.PI)), w: bobotBadan([0, y, 0]) }; }, O), tepi);
  const majuB = (x, y) => { const [hw, zf] = badan(y); return zf * Math.pow(1 - Math.pow(Math.abs(x) / hw, 2.3), 1 / 2.3); };
  tambah('Belahan', grid(6, 40, (u, v) => { const x = (u - 0.5) * 0.03, y = lerp(0.612, 1.034, v); return { p: [x, y, majuB(x, y) + 0.004 * Math.sin(u * Math.PI) + 0.0008], w: bobotBadan([x, y, 0]) }; }, { ...O, balik: 'depan' }), tepi);
  [1.028, 0.982, 0.932, 0.843, 0.78, 0.7].forEach((y, i) => tambah(`Kancing_${i + 1}`, bola([0, y, majuB(0, y) + 0.006], [0.0095, 0.0095, 0.0045], 18, 10, bobotBadan([0, y, 0]), O, (p, d) => [p[0], p[1], p[2] - 0.0022 * gauss(Math.hypot(d[0], d[1]), 0.5)]), kancing));
  tambah('Sabuk', grid(120, 6, (u, v) => { const th = (u * 2 - 1) * Math.PI, y = lerp(0.856, 0.886, v); return { p: titikBadan(th, y, 0.0065 * Math.pow(Math.sin(clamp(v, 0.02, 0.98) * Math.PI), 0.4)), w: bobotBadan([0, y, 0]) }; }, O), sabuk);
  const rk = kurva([[0.158, 0.245, 0.228, -0.224], [0.3, 0.249, 0.226, -0.23], [0.56, 0.245, 0.228, -0.232], [0.64, 0.225, 0.215, -0.22]]);
  tambah('Rok', grid(128, 26, (u, v) => { const th = (u * 2 - 1) * Math.PI, y = lerp(0.158, 0.64, v), [hw, zf, zb] = rk(y), s = Math.sin(th), c = Math.cos(th), lipat = 0.007 * smooth(0.62, 0.655, th) * (1 - smooth(0.655, 1.5, th)), g = 0.003 * Math.sin(th * 9 + 1) * (1 - v) + lipat, p = [(hw + g) * spow(s, 0.83), y, ((c > 0 ? zf : -zb) + g) * spow(c, 0.83)]; return { p, uv: [u * 3, v], w: bobotRok(p) }; }, O), rok);
  tambah('Tepi_rok', grid(160, 3, (u, v) => { const th = (u * 2 - 1) * Math.PI, [hw, zf, zb] = rk(0.158), k = 1 - 0.05 * v, p = [hw * k * spow(Math.sin(th), 0.83), 0.158 + 0.02 * v, (Math.cos(th) > 0 ? zf : -zb) * k * spow(Math.cos(th), 0.83)]; return { p, w: bobotRok(p) }; }, O), sol);
  return { grup, skeleton, tulang: obj, meshes };
}
