# Baget Animation Blender

Bahan dan alat untuk membuat film animasi komedi **Baget Animation (Gang Holiwud)** dengan Blender.

![Bu Yati: gambar asli dan model 3D uji](05-Hasil/Tes-Meshy-Bu-Yati/Perbandingan-asli-dan-Meshy.png)

*Gambar asli Bu Yati dan model kepala uji. Model uji dibuat dengan [Meshy](https://www.meshy.ai) (CC BY 4.0).*

## Isi

| Folder | Isi |
|---|---|
| `01-Karakter` | Gambar resmi 10 tokoh dan bahan rig |
| `02-Lokasi` | Gambar tempat |
| `04-Film` | Data adegan |
| `05-Hasil` | Video dan gambar percobaan |
| `06-Repo` | Tautan ke 5 repo pihak lain |
| `Script` | Script Blender, rig 2D, lipsync, three.js, dan Kaggle |
| `.claude/skills` | 14 skill untuk Claude Code |

Posisi terakhir dan langkah berikutnya ada di [CLAUDE.md](CLAUDE.md). Cara pakai alatnya ada di [BACA-DULU.md](BACA-DULU.md).

## Melanjutkan di komputer lain

```bash
git clone https://github.com/asistensnap/baget-animation-blender
cd baget-animation-blender
bash pasang.sh
```

`pasang.sh` mengunduh kelima repo pihak lain dan memasang paketnya. Butuh Git, Python 3.12, Node.js, dan Blender 5.3.

## Yang tidak ada di sini

- `film.blend` dari tes 3D lama (204 MB, melebihi batas GitHub). Bisa dibuat lagi dengan `Script/blender3d`.
- Paket program seperti `node_modules` dan `.venv`. `pasang.sh` memasangnya lagi.
- Kunci dan kata sandi.

## Hak cipta

Tokoh, gambar, video, dan nama Baget Animation adalah milik Baget Animation. Semua hak dilindungi. Repo ini public supaya bisa dilihat, bukan izin untuk memakai tokohnya.

Repo di `06-Repo` milik pembuatnya masing-masing:
[charbaby](https://github.com/directed-games/charbaby),
[humanoit](https://github.com/azakhary/humanoit),
[mesh-2-hair](https://github.com/vibegameengine/mesh-2-hair),
[handcraft](https://github.com/kevintngo/handcraft) (kode MIT), dan
[squirrel-view](https://github.com/Zambrini/squirrel-view-opus-5-6) (tanpa lisensi, hanya ditautkan).
Skill di `.claude/skills` berasal dari charbaby dan humanoit (MIT), lisensinya di `.claude/skills/LISENSI`.
