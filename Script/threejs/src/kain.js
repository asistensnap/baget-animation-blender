// Tekstur yang dibuat dengan kode, jadi bebas dipakai tanpa lisensi pihak lain.
import * as THREE from 'three';
export function acak(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function kanvas(w, h, gambar, ulang = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; gambar(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (ulang) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
function bintik(g, w, h, r, kuat) { const im = g.getImageData(0, 0, w, h), d = im.data; for (let i = 0; i < d.length; i += 4) { const n = (r() - 0.5) * kuat; d[i] += n; d[i + 1] += n; d[i + 2] += n; } g.putImageData(im, 0, 0); }
function bunga(g, x, y, R, rot, warna, inti) {
  g.save(); g.translate(x, y); g.rotate(rot);
  for (let i = 0; i < 5; i++) {
    g.save(); g.rotate(i * Math.PI * 2 / 5); const gr = g.createLinearGradient(0, 0, 0, -R); gr.addColorStop(0, inti); gr.addColorStop(0.45, warna[0]); gr.addColorStop(1, warna[1]); g.fillStyle = gr;
    g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-R * 0.55, -R * 0.35, -R * 0.42, -R * 1.02, -R * 0.06, -R * 0.95); g.lineTo(0, -R * 0.88); g.lineTo(R * 0.06, -R * 0.95); g.bezierCurveTo(R * 0.42, -R * 1.02, R * 0.55, -R * 0.35, 0, 0); g.fill();
    g.strokeStyle = 'rgba(214,112,70,.45)'; g.lineWidth = R * 0.022; for (const q of [-0.13, 0, 0.13]) { g.beginPath(); g.moveTo(0, -R * 0.12); g.quadraticCurveTo(q * R, -R * 0.4, q * R * 1.7, -R * 0.68); g.stroke(); } g.restore();
  }
  g.fillStyle = '#e8902f'; g.beginPath(); g.arc(0, 0, R * 0.13, 0, 7); g.fill(); g.fillStyle = '#f6c56a'; g.beginPath(); g.arc(0, 0, R * 0.06, 0, 7); g.fill(); g.restore();
}
export const kainBunga = () => kanvas(1024, 1024, (g, w, h) => {
  const r = acak(7); g.fillStyle = '#858a5a'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) { g.fillStyle = r() < 0.5 ? 'rgba(98,110,48,.10)' : 'rgba(156,164,92,.09)'; g.beginPath(); g.arc(r() * w, r() * h, 20 + r() * 60, 0, 7); g.fill(); }
  const ada = [], jauh = (x, y, d) => ada.every(([a, b, e]) => { const dx = Math.min(Math.abs(a - x), w - Math.abs(a - x)), dy = Math.min(Math.abs(b - y), h - Math.abs(b - y)); return Math.hypot(dx, dy) > d + e; });
  const taruh = (n, R0, R1, warna, inti, jarak) => { let k = 0, coba = 0; while (k < n && coba++ < 6000) { const x = r() * w, y = r() * h, R = R0 + r() * (R1 - R0); if (!jauh(x, y, R * jarak)) continue; ada.push([x, y, R * jarak]); k++; const a = r() * 7; for (const ox of [-w, 0, w]) for (const oy of [-h, 0, h]) bunga(g, x + ox, y + oy, R, a, warna, inti); } };
  taruh(17, 56, 68, ['#f0b48f', '#f6cdb0'], '#dd7440', 1.22); taruh(14, 34, 44, ['#e89a76', '#efb595'], '#d2683a', 1.15); taruh(38, 17, 24, ['#e69a35', '#efae4b'], '#b9641c', 1.25);
  bintik(g, w, h, r, 13);
});
export const kainRok = () => kanvas(512, 512, (g, w, h) => { const r = acak(3); g.fillStyle = '#573d36'; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { g.strokeStyle = r() < 0.5 ? 'rgba(30,16,12,.10)' : 'rgba(130,88,74,.07)'; g.beginPath(); const x = r() * w; g.moveTo(x, 0); g.lineTo(x + (r() - 0.5) * 8, h); g.stroke(); } bintik(g, w, h, r, 14); });
export const helaiRambut = () => kanvas(1024, 256, (g, w, h) => {
  const r = acak(11); g.fillStyle = '#6a6465'; g.fillRect(0, 0, w, h); const wr = ['rgba(52,46,46,', 'rgba(74,67,66,', 'rgba(134,127,123,', 'rgba(156,149,144,', 'rgba(108,99,95,'];
  for (let i = 0; i < 2600; i++) { const x = r() * w, d = (r() - 0.5) * 10; g.strokeStyle = wr[Math.floor(r() * 5)] + (0.12 + r() * 0.34) + ')'; g.lineWidth = 0.6 + r() * 2; for (const o of [-w, 0, w]) { g.beginPath(); g.moveTo(x + o, 0); g.lineTo(x + d + o, h); g.stroke(); } }
});
export const bolaMata = () => kanvas(8, 512, (g, w, h) => { // v = sudut dari pusat iris
  const im = g.createImageData(w, h), mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
  for (let y = 0; y < h; y++) { const a = (y / h) * 180; let c;
    if (a < 11) c = [14, 9, 7]; else if (a < 12.5) c = mix([14, 9, 7], [92, 48, 20], (a - 11) / 1.5); else if (a < 23) c = mix([92, 48, 20], [150, 86, 38], (a - 12.5) / 10.5); else if (a < 26) c = mix([150, 86, 38], [40, 22, 14], (a - 23) / 3); else if (a < 28) c = mix([40, 22, 14], [244, 238, 230], (a - 26) / 2); else c = mix([244, 238, 230], [226, 196, 180], Math.min(1, (a - 28) / 55));
    for (let x = 0; x < w; x++) im.data.set([...c, 255], (y * w + x) * 4); }
  g.putImageData(im, 0, 0);
}, false);
