// Pose dan gerakan. Sudut (radian) memakai sumbu dunia pada pose awal, jadi berlaku juga untuk rig hasil Blender.
import * as THREE from 'three';
import { smooth, clamp } from './alat.js';
const S = Math.sin, PI2 = Math.PI * 2;
export const siapkan = (akar) => { // catat pose awal setiap tulang
  const rig = { akar, tulang: {}, mesh: [] }; akar.updateMatrixWorld(true); const inv = new THREE.Quaternion(); akar.getWorldQuaternion(inv).invert();
  akar.traverse((o) => { if (o.isBone) { const w = new THREE.Quaternion(); o.getWorldQuaternion(w); rig.tulang[o.name] = { b: o, q: o.quaternion.clone(), p: o.position.clone(), w: inv.clone().multiply(w) }; } if (o.morphTargetInfluences) rig.mesh.push(o); });
  for (const t of Object.values(rig.tulang)) { const i = t.b.parent && t.b.parent.isBone ? rig.tulang[t.b.parent.name].w.clone().invert() : new THREE.Quaternion(); t.pi = i; } return rig;
};
const e = new THREE.Euler(), q = new THREE.Quaternion(), v = new THREE.Vector3();
export function terapkan(rig, pose, tambahan = {}) {
  for (const [n, t] of Object.entries(rig.tulang)) {
    const a = pose.t[n] || [0, 0, 0], b = tambahan[n] || [0, 0, 0]; e.set(a[0] + b[0], a[1] + b[1], a[2] + b[2]); q.setFromEuler(e); t.b.quaternion.copy(t.w).invert().multiply(q).multiply(t.w).premultiply(t.q);
    const g = pose.g && pose.g[n]; t.b.position.copy(t.p); if (g) t.b.position.add(v.set(...g).applyQuaternion(t.pi));
  }
  for (const m of rig.mesh) for (const [k, i] of Object.entries(m.morphTargetDictionary)) m.morphTargetInfluences[i] = pose.m[k] || 0;
}
const kepal = (t, s, k, telunjuk = true) => { const z = s === 'L' ? -1 : 1; for (const j of ['middle', 'ring', 'pinky', ...(telunjuk ? ['index'] : [])]) { t[`${j}_1_${s}`] = [0, 0, z * 1.35 * k]; t[`${j}_2_${s}`] = [0, 0, z * 1.45 * k]; } t[`thumb_1_${s}`] = [0, z * 0.35 * k, z * 0.3 * k]; };
const kedip = (t, w) => { const k = Math.max(0, 1 - Math.abs(((w % 3.4) - 3.1) / 0.09)); tutupMata(t, k); };
export const tutupMata = (t, k) => { for (const s of ['L', 'R']) { t[`lid_up_${s}`] = [0.74 * k, 0, 0]; t[`lid_dn_${s}`] = [-0.34 * k, 0, 0]; } };
const melotot = (t, k) => { for (const s of ['L', 'R']) { t[`lid_up_${s}`] = [-0.38 * k, 0, 0]; t[`lid_dn_${s}`] = [0.1 * k, 0, 0]; } };
const napas = (t, w, k = 1) => { const n = S(w * 1.9) * k; t.chest = [-0.014 * n, 0, 0]; t.shoulder_L = [0, 0, 0.018 * n]; t.shoulder_R = [0, 0, -0.018 * n]; t.head = [0.012 * n, 0, 0]; };
const UCAP = [['A', 0], ['I', .16], ['E', .3], ['O', .46], [null, .6], ['U', .74], ['A', .88], ['E', 1.04], ['A', 1.2], [null, 1.34], ['O', 1.52], ['I', 1.68], ['A', 1.84], ['U', 2.0], [null, 2.14]];
export const bicara = (m, w, k = 1) => { const T = 2.4, x = w % T; UCAP.forEach(([n, a], i) => { if (!n) return; const b = i + 1 < UCAP.length ? UCAP[i + 1][1] : T, c = (a + b) / 2, d = Math.abs(x - c) / ((b - a) * 0.85); if (d < 1) m[n] = Math.max(m[n] || 0, k * 0.9 * (1 - d * d)); }); };

export const GERAK = {
  Diam: { lama: 6.8, f(w) { const t = {}, m = {}; napas(t, w); kedip(t, w); t.eye_L = t.eye_R = [0, 0.16 * (smooth(1.2, 1.4, w) - smooth(2.3, 2.5, w)) - 0.18 * (smooth(4, 4.2, w) - smooth(5.1, 5.3, w)), 0]; t.head[1] = t.eye_L[1] * 0.5; return { t, m }; } },
  Jalan: { lama: 1.2, f(w) { const t = {}, m = {}, p = w / 1.2 * PI2, a = S(p); t.thigh_L = [-0.3 * a, 0, 0]; t.thigh_R = [0.3 * a, 0, 0]; t.shin_L = [0.42 * Math.max(0, S(p + 1.75)), 0, 0]; t.shin_R = [0.42 * Math.max(0, S(p + 1.75 + Math.PI)), 0, 0]; t.foot_L = [0.14 * a - 0.2 * Math.max(0, S(p + 1.75)), 0, 0]; t.foot_R = [-0.14 * a - 0.2 * Math.max(0, S(p + 1.75 + Math.PI)), 0, 0];
    const L = S(p + Math.PI / 2); t.hips = [0, 0.08 * a, 0.05 * L]; t.spine = [0.03, -0.08 * a, -0.05 * L]; t.chest = [0, -0.07 * a, -0.03 * L]; t.head = [-0.02, 0.07 * a, 0.03 * L]; t.upper_arm_L = [0.42 * a, 0, 0.13]; t.upper_arm_R = [-0.42 * a, 0, -0.13]; t.forearm_L = [-0.35 + 0.18 * a, 0, 0]; t.forearm_R = [-0.35 - 0.18 * a, 0, 0]; kepal(t, 'L', 0.35); kepal(t, 'R', 0.35); return { t, m, g: { hips: [-0.018 * L, 0.012 * Math.cos(p * 2) - 0.012, 0] } }; } },
  Ngomel: { lama: 4.8, f(w) { const t = {}, m = {}; napas(t, w, 1.4); kedip(t, w * 1.0); bicara(m, w); const p = S(w / 4.8 * PI2 * 7), a = S(w / 4.8 * PI2); // telunjuk kanan menunjuk, tangan kiri di pinggang
    t.upper_arm_R = [-0.62 + 0.04 * p, 0, -0.3]; t.forearm_R = [-1.15 + 0.17 * p, 0, 0.12]; t.hand_R = [0.12 * p, 0, 0]; kepal(t, 'R', 1, false); t.upper_arm_L = [0.32, 0, 0.72]; t.forearm_L = [-0.25, 0, -1.55]; t.hand_L = [0, 0, -0.35]; kepal(t, 'L', 0.4);
    t.spine = [0.05, 0.05 * a, 0]; t.chest[0] += 0.03 * p; t.neck = [0.05, 0, 0]; t.head = [0.05 + 0.04 * p, 0.12 * a, 0.05 * S(w / 4.8 * PI2 * 2)]; return { t, m }; } },
  Kaget: { lama: 3, f(w) { const t = {}, m = {}, k = smooth(0.35, 0.55, w) * (1 - smooth(2.3, 2.8, w)), g = k * S(w * 34) * 0.008; napas(t, w); melotot(t, k); m.kaget = k; t.spine = [-0.1 * k, 0, 0]; t.head = [-0.08 * k + g, 0, 0]; for (const [s, z] of [['L', 1], ['R', -1]]) { t[`upper_arm_${s}`] = [-0.45 * k, 0, z * 0.5 * k]; t[`forearm_${s}`] = [-1.75 * k, 0, z * -0.25 * k]; } return { t, m, g: { hips: [0, 0.03 * smooth(0.35, 0.45, w) * (1 - smooth(0.45, 0.62, w)), 0] } }; } },
  Senang: { lama: 3.6, f(w) { const t = {}, m = {}, p = S(w / 3.6 * PI2 * 5); napas(t, w); kedip(t, w); m.senyum = 1; t.upper_arm_R = [-0.35, 0, -1.55]; t.forearm_R = [-0.5, 0, -0.95 + 0.32 * p]; t.hand_R = [0, 0, 0.15 * p]; t.head = [0, 0, 0.07 * S(w / 3.6 * PI2)]; t.hips = [0, 0, 0.02 * S(w / 3.6 * PI2 * 2)]; return { t, m }; } },
};
export function klip(rig, nama, fps = 30) { // untuk ekspor GLB
  const { lama, f } = GERAK[nama], n = Math.round(lama * fps), tm = [], Q = {}, P = [], M = rig.mesh.map(() => []);
  for (let i = 0; i <= n; i++) { const w = i / fps; tm.push(w); terapkan(rig, f(i === n ? 0 : w)); for (const [k, t] of Object.entries(rig.tulang)) (Q[k] ||= []).push(...t.b.quaternion.toArray()); P.push(...rig.tulang.hips.b.position.toArray()); rig.mesh.forEach((m, j) => M[j].push(...m.morphTargetInfluences)); }
  const tr = []; for (const k in Q) { const a = Q[k]; let gerak = false; for (let i = 4; i < a.length; i++) if (Math.abs(a[i] - a[i % 4]) > 1e-5) { gerak = true; break; } const awal = rig.tulang[k].q.toArray(), beda = awal.some((x, i) => Math.abs(x - a[i]) > 1e-5); if (gerak || beda) tr.push(new THREE.QuaternionKeyframeTrack(`${k}.quaternion`, tm, a)); }
  tr.push(new THREE.VectorKeyframeTrack('hips.position', tm, P)); rig.mesh.forEach((m, j) => { if (M[j].some((x) => x > 1e-4)) tr.push(new THREE.NumberKeyframeTrack(`${m.name}.morphTargetInfluences`, tm, M[j])); });
  terapkan(rig, { t: {}, m: {} }); return new THREE.AnimationClip(nama, lama, tr);
}
export { clamp };
