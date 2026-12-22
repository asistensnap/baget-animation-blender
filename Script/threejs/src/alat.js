// Alat bantu bentuk: kurva, grid, bobot tulang, normal halus.
import * as THREE from 'three';
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const lerp = (a, b, t) => a + (b - a) * t;
export const gauss = (d, s) => Math.exp(-(d * d) / (s * s));
export const spow = (v, p) => Math.sign(v) * Math.pow(Math.abs(v), p);

// Interpolasi pchip: halus, tidak melewati titik ukur. pts = [[x, a, b, ...], ...]
export function kurva(pts) {
  const p = [...pts].sort((a, b) => a[0] - b[0]), n = p.length, k = p[0].length - 1, m = [];
  for (let c = 1; c <= k; c++) {
    const d = [], s = [];
    for (let i = 0; i < n - 1; i++) d.push((p[i + 1][c] - p[i][c]) / (p[i + 1][0] - p[i][0]));
    for (let i = 0; i < n; i++) {
      if (i === 0) s.push(d[0]); else if (i === n - 1) s.push(d[n - 2]);
      else s.push(d[i - 1] * d[i] <= 0 ? 0 : 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]));
    }
    m.push(s);
  }
  return (x) => {
    x = clamp(x, p[0][0], p[n - 1][0]);
    let i = 0; while (i < n - 2 && x > p[i + 1][0]) i++;
    const h = p[i + 1][0] - p[i][0], t = (x - p[i][0]) / h, t2 = t * t, t3 = t2 * t, out = [];
    for (let c = 1; c <= k; c++) out.push((2 * t3 - 3 * t2 + 1) * p[i][c] + (t3 - 2 * t2 + t) * h * m[c - 1][i] + (-2 * t3 + 3 * t2) * p[i + 1][c] + (t3 - t2) * h * m[c - 1][i + 1]);
    return out;
  };
}

// Normal halus lintas sambungan: titik di posisi sama berbagi normal.
export function normalHalus(pos, index) {
  const n = pos.length / 3, key = new Map(), id = new Int32Array(n);
  for (let i = 0; i < n; i++) {
    const k = `${Math.round(pos[i * 3] * 2e4)},${Math.round(pos[i * 3 + 1] * 2e4)},${Math.round(pos[i * 3 + 2] * 2e4)}`;
    if (!key.has(k)) key.set(k, key.size); id[i] = key.get(k);
  }
  const acc = new Float64Array(key.size * 3);
  for (let i = 0; i < index.length; i += 3) {
    const [a, b, c] = [index[i] * 3, index[i + 1] * 3, index[i + 2] * 3];
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2];
    const vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    const f = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx];
    for (const v of [index[i], index[i + 1], index[i + 2]]) for (let q = 0; q < 3; q++) acc[id[v] * 3 + q] += f[q];
  }
  const out = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const o = id[i] * 3, l = Math.hypot(acc[o], acc[o + 1], acc[o + 2]) || 1;
    if (l === 1 && !acc[o] && !acc[o + 1] && !acc[o + 2]) { out[i * 3 + 2] = 1; continue; }
    for (let q = 0; q < 3; q++) out[i * 3 + q] = acc[o + q] / l;
  }
  return out;
}

// fn(u, v) -> { p:[x,y,z], w:[[tulang,bobot],...], uv?:[u,v], c?:[r,g,b] }; morf = { nama: fn(u,v)->[x,y,z] }
export function grid(nu, nv, fn, { tulang, morf = null, balik = null, normalMorf = true } = {}) {
  const pos = [], uv = [], si = [], sw = [], col = [], idx = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
    const r = fn(i / nu, j / nv); pos.push(...r.p); uv.push(...(r.uv || [i / nu, j / nv])); if (r.c) col.push(...r.c);
    const w = r.w.filter((e) => e[1] > 1e-4).sort((a, b) => b[1] - a[1]).slice(0, 4), s = w.reduce((a, e) => a + e[1], 0);
    for (let q = 0; q < 4; q++) { si.push(w[q] ? tulang[w[q][0]] : 0); sw.push(w[q] ? w[q][1] / s : 0); }
  }
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; idx.push(a, b, d, a, d, c); }
  let nrm = normalHalus(pos, idx);
  // Arah permukaan: otomatis menjauh dari pusat, kecuali ditentukan.
  const N = pos.length / 3, ct = [0, 0, 0]; for (let i = 0; i < N; i++) for (let q = 0; q < 3; q++) ct[q] += pos[i * 3 + q] / N;
  let dot = 0; for (let i = 0; i < N; i++) for (let q = 0; q < 3; q++) dot += (pos[i * 3 + q] - ct[q]) * nrm[i * 3 + q];
  if (balik === 'depan') { dot = 0; for (let i = 0; i < N; i++) dot += nrm[i * 3 + 2]; }
  if (dot < 0) { for (let i = 0; i < idx.length; i += 3) [idx[i + 1], idx[i + 2]] = [idx[i + 2], idx[i + 1]]; nrm = normalHalus(pos, idx); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); if (col.length) g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(sw, 4)); g.setIndex(idx);
  if (morf) {
    g.morphTargetsRelative = true; g.morphAttributes.position = []; if (normalMorf) g.morphAttributes.normal = []; g.userData.morf = Object.keys(morf);
    for (const nama of g.userData.morf) {
      const mp = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) mp.push(...morf[nama](i / nu, j / nv));
      if (normalMorf) { const mn = normalHalus(mp, idx); g.morphAttributes.normal.push(new THREE.Float32BufferAttribute(mn.map((v, i) => v - nrm[i]), 3)); }
      g.morphAttributes.position.push(new THREE.Float32BufferAttribute(mp.map((v, i) => v - pos[i]), 3));
    }
  }
  return g;
}

// Tabung melalui titik: sec = [[x,y,z,r1,r2],...]; r1 mendatar (x), r2 kedalaman (z)
export function tabung(sec, nu, nv, bobot, opt) {
  const k = kurva(sec.map((s, i) => [i / (sec.length - 1), ...s])), up = new THREE.Vector3(0, 0, 1);
  return grid(nu, nv, (u, v) => {
    const c = k(v), a = k(Math.max(0, v - 0.02)), b = k(Math.min(1, v + 0.02));
    const T = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]).normalize(), X = new THREE.Vector3().crossVectors(T, up).normalize(), Z = new THREE.Vector3().crossVectors(X, T).normalize();
    const th = u * Math.PI * 2, cx = Math.cos(th) * c[3], cz = Math.sin(th) * c[4];
    const p = [c[0] + X.x * cx + Z.x * cz, c[1] + X.y * cx + Z.y * cz, c[2] + X.z * cx + Z.z * cz];
    return { p, w: bobot(p, v), uv: opt.uv ? opt.uv(u, v, p) : [u, v] };
  }, opt);
}
// Bola lonjong dengan fungsi ubah bentuk opsional
export function bola(c, r, nu, nv, w, opt, ubah) {
  return grid(nu, nv, (u, v) => {
    const th = u * Math.PI * 2, ph = v * Math.PI, d = [Math.sin(ph) * Math.sin(th), Math.cos(ph), Math.sin(ph) * Math.cos(th)];
    let p = [c[0] + d[0] * r[0], c[1] + d[1] * r[1], c[2] + d[2] * r[2]]; if (ubah) p = ubah(p, d);
    return { p, w: typeof w === 'function' ? w(p) : w };
  }, opt);
}
