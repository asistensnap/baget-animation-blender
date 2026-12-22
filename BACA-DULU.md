# Baget Animation Blender

## Cara menambah karakter
1. Salin folder `01-Karakter\_CONTOH`, lalu ganti namanya. Contoh: `Pak-Darmo`.
2. Masukkan gambar karakter ke `1-gambar`.
3. Isi `data-karakter.txt` semampunya. Bagian yang kosong tidak apa-apa.

## Gambar yang bagus
- Satu karakter saja, seluruh badan terlihat, latar polos.
- Ada tampak depan, samping, dan belakang. Tambahkan close-up wajah jika ada.
- Tangan agak jauh dari badan dan jari terlihat jelas.
- Pakaian dan rambut sama di semua gambar.

## Isi folder
| Folder | Isi |
|---|---|
| 01-Karakter | Satu folder untuk setiap karakter |
| 02-Lokasi | Rumah, dapur, gang, dan tempat lain |
| 03-Properti | Motor, kursi, makanan, dan benda lain |
| 04-Film | Naskah dan adegan, satu folder per film |
| 05-Hasil | Video dan gambar jadi |
| 06-Repo | Repo pihak lain |
| Script | Script Blender dan notebook Google Colab |

Di dalam folder karakter, `2-model` dan `3-rig` diisi belakangan dengan hasil Blender. `4-suara` untuk contoh suara karakter.

## Bu Yati 3D
- Klik dua kali `Buka-Bu-Yati.html` untuk melihat, menggerakkan, dan menguji suara. Tidak perlu internet.
- `01-Karakter\Bu-Yati\3-rig\Bu-Yati.glb` adalah model dengan tulang dan gerakan. Di Blender: File > Import > glTF 2.0.
- `Script\kaggle\Bu-Yati-3D.ipynb` adalah notebook untuk membuat versi AI. Buka colab.research.google.com dengan akun Baget, pilih Upload notebook, lalu Run all (GPU T4 terpilih otomatis). Bisa juga dipakai di Kaggle.
- File hasil di Colab hanya sementara. Unduh `Bu-Yati-AI.zip` sebelum Colab ditutup.
- Hasilnya (`Bu-Yati-AI.glb`) bisa dibuka lewat tombol "Buka GLB" di `Buka-Bu-Yati.html`.

Untuk mengubah model: edit `Script\threejs\src`, lalu jalankan `node build.mjs` di folder `Script\threejs`.

## Bu Yati berjalan (rig 2D)
- Hasil: `05-Hasil/Bu-Yati-Jalan/`
- Potong bagian badan: `python Script/rig2d/potong_bu_yati.py cek.png`
- Buat video: `python Script/rig2d/jalan.py film <latar.png> <hasil.mp4>`
- Latar hijau: `python Script/rig2d/jalan.py hijau <hasil.mp4>`
- Karakter lain: ikuti `Script/rig2d/RESEP-KARAKTER-BARU.md`

## Film Short: Bu Yati dan Alin mengobrol (tegak 1080x1920)
- Hasil: `05-Hasil/Short-Bu-Yati-Alin/`
- Dialog ada di `Script/rig2d/naskah.py`. Ganti kalimatnya di situ.
- Suara tokoh jadi gerak bibir: `python suara_short.py <suara.wav> <waktu.json> Y=<bu-yati.mp3>,<kata.json> A=<alin.mp3>,<kata.json>`
- Latar tegak: `python latar_tegak.py <latar.npz>`
- Cek beberapa gambar: `python film_short.py <waktu.json> <latar.npz> cek.png 2,8,20`
- Buat film: `python film_short.py <waktu.json> <latar.npz> <hasil.mp4>`
- Suara langkah dan desir kamera: `python efek.py <waktu.json> <suara.wav> <hasil.wav>`
- Teks dialog di layar: `python teks.py <waktu.json> <film.mp4> <hasil.mp4> <suara.wav>`

## Film 3D (percobaan pertama, tokohnya tidak dipakai lagi)
Tokoh 3D pahatan di `Script/blender3d` tidak mirip gambar resmi, jadi dihentikan. Tokoh berikutnya dibuat dari gambar resmi lewat Meshy. Posisi terakhir dan urutan kerja ada di `CLAUDE.md`.

Yang masih berguna di `Script/blender3d`: `adegan.py` (gang, cahaya, kamera), `gerak3d.py` (akting dan bibir), `render3d.py` (render), `suasana.py` (suara gang).
Contoh perintah, dijalankan dari folder itu. Blender: `D:/Blender/5.3/blender.exe`.
1. Buat tokoh lama: `blender -b --factory-startup --python buat.py -- yati yati.blend 1` (Alin: `alin alin.blend .9`)
2. Susun adegan: `blender -b --factory-startup --python adegan.py -- yati.blend alin.blend film.blend`
3. Render: `blender -b film.blend --python render3d.py -- waktu.json folder_gambar 0 999 1`

## Repo pihak lain
Ada di `06-Repo`. Pasang di komputer baru dengan `bash pasang.sh`. Keterangannya di `CLAUDE.md`.
