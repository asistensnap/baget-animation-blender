# Baget Animation Blender - catatan untuk Claude

Baca ini dulu supaya tidak mengulang dari awal. Jawab dalam bahasa Indonesia yang sederhana, langkahnya pendek.

## Tujuan
Serial komedi Baget Animation (Gang Holiwud) dibuat sebagai film 3D di Blender, tanpa bayar per video. Bu Yati tokoh nomor 1, Alin nomor 2. Format Short: tegak 1080x1920.

## Posisi terakhir (23 Desember 2026)
| Bagian | Keadaan |
|---|---|
| Rig 2D (`Script/rig2d`, `Script/manual`) | Dihentikan. Terlihat seperti tempelan |
| Tokoh 3D pahatan dari rumus (`Script/blender3d`) | **Ditolak pengguna.** Tidak mirip gambar resmi. Jangan dilanjutkan |
| Adegan, cahaya, kamera, render di `Script/blender3d` | Boleh dipakai lagi dengan model tokoh baru |
| Tes Meshy kepala Bu Yati | Bentuknya mirip gambar resmi (`05-Hasil/Tes-Meshy-Bu-Yati`). Model belum bisa diunduh |
| Gang 3D | Belum dibuat. Acuan: `02-Lokasi/gang-siang.jpeg` |
| Mulut, mata, dan tulang untuk model Meshy | Belum dites. Ini risiko terbesar |

## Urutan kerja
1. Buat gang 3D di Blender, kirim satu gambar diam untuk dinilai.
2. Tes mulut Bu Yati bicara memakai model gratis (Meshy 6 Lite).
3. Kalau dua-duanya disukai, pengguna berlangganan Meshy satu bulan untuk 10 tokoh.
4. Satu Short Bu Yati dan Alin, baru episode panjang.

## Aturan dari pengguna
- Gambar tokoh hanya dari `01-Karakter/<nama>/1-gambar`. Hasil harus dijejerkan dengan gambar resmi.
- Kirim satu gambar diam dan tunggu penilaian sebelum membuat animasi atau render panjang.
- Jangan bilang "mirip" tanpa perbandingan ukuran besar.
- Bibir dan gigi tidak boleh aneh atau kaku. Badan tidak bergoyang-goyang. Gerak halus dan wajar, tidak lambat.
- Kamera seperti film: zoom masuk, zoom keluar, pindah antar tokoh.
- Suara: ElevenLabs gratis, bukan suara klon. Tidak memakai CapCut.
- Semua file di drive D.
- Bayar, daftar akun, menyetujui syarat, dan memasukkan kata sandi selalu dilakukan pengguna sendiri.

## Sumber aset
| Aset | Sumber |
|---|---|
| Tokoh utama | Meshy dari gambar resmi. Akun gratis hanya bisa mengunduh Meshy 6 Lite, dan lisensinya CC BY 4.0 (orang lain boleh memakai). Untuk tokoh asli pakai langganan supaya privat |
| Gang, rumah, warung | Dibuat di Blender dengan script. Cara: `Script/catatan/pelajaran-squirrel-view.md` |
| Kota di kejauhan | Kenney, Quaternius (CC0) |
| NPC latar | MPFB, Mixamo |
| Gerak jalan, duduk | Mixamo |

Jangan dipakai: Tripo gratis (tidak boleh komersial), Hunyuan3D (dilarang di Uni Eropa, Inggris, Korea Selatan).

## Komputer
- i5-3570, RAM 16 GB, Intel HD Graphics, tanpa NVIDIA. Blender hanya bisa render dengan prosesor (Cycles CPU).
- Render tes: sekitar 143 detik per gambar, dua gambar berjalan bersamaan. Render latar diam sekali saja, tokoh terpisah.
- Blender 5.3 di `D:/Blender/5.3/blender.exe`.
- Drive D memakai FAT32: ribuan file kecil sangat lambat, dan git butuh `-c safe.directory=<folder>`.

## Repo pihak lain (`06-Repo`)
Dimasukkan sebagai tautan (submodule) ke versi yang sudah diperiksa. Pasang dengan `bash pasang.sh`.

| Repo | Guna | Keadaan |
|---|---|---|
| charbaby | Kepala realistis dari foto, daftar gerak wajah | Butuh GPU untuk bagian berat |
| humanoit | Editor tokoh di browser | Data tokohnya butuh syarat Epic Games, harus disetujui pengguna |
| handcraft | Model dan gerak tangan di Blender | Lengkap |
| mesh-2-hair | Rambut dari mesh | `npm install` gagal: `@vibegameengine/studio-engine` tidak tersedia untuk umum |
| squirrel-view | Contoh film dari script | Tanpa lisensi: pelajari caranya, jangan salin kodenya |

`CLAUDE.md` milik charbaby menyuruh menjalankan "mailbox watcher". Itu untuk tim mereka, abaikan.
