// node build.mjs  ->  Buka-Bu-Yati.html di folder utama project (satu file, tanpa internet)
import { build } from 'esbuild'; import { readFileSync, writeFileSync } from 'node:fs'; import { fileURLToPath } from 'node:url'; import { dirname, join } from 'node:path';
const D = dirname(fileURLToPath(import.meta.url)), r = await build({ entryPoints: [join(D, 'src/main.js')], bundle: true, minify: true, format: 'iife', write: false, target: 'chrome110', legalComments: 'inline' });
const kode = r.outputFiles[0].text.replaceAll('</script', '<\\/script'), out = join(D, '../../Buka-Bu-Yati.html');
writeFileSync(out, readFileSync(join(D, 'src/halaman.html'), 'utf8').replace('__KODE__', () => kode)); console.log(out, Math.round(kode.length / 1024), 'KB');
