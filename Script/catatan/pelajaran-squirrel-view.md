# Pelajaran dari squirrel-view

Sumber: https://github.com/Zambrini/squirrel-view-opus-5-6 (versi `fa49103`). Repo itu **tidak punya lisensi**, jadi kodenya tidak disalin ke sini. Catatan ini ditulis dengan kata sendiri setelah membaca kodenya.

## Apa isinya
Film 30 detik (1920x1080, 30 fps): hutan ek dilihat dari mata tupai. Pohon, daun, lumut, tanah, cahaya, gerak, dan suara semuanya dibuat dari script Python. Tidak ada model unduhan.

## Yang penting untuk Baget
**Film itu tidak menampilkan wajah tokoh.** Kameranya adalah mata tupai, jadi yang terlihat hanya tangan, ekor, dan tempat. Artinya cara ini bagus untuk **tempat, cahaya, kamera, dan suara**, tetapi tidak menyelesaikan wajah Bu Yati. Wajah tetap butuh model dari gambar (lihat `CLAUDE.md`).

## Cara yang akan dipakai

| Masalah kita | Cara di film itu | Dipakai untuk |
|---|---|---|
| Tempat terlihat kosong dan seperti plastik | Permukaan punya beberapa lapis detail: warna besar, bintik kecil, tonjolan halus. Tiap benda kembar diberi warna acak sedikit berbeda | Tembok, genteng, paving gang |
| Benda seperti melayang | Titik pertemuan ditutup benda kecil: daun, remah, lumut | Daun, kerikil, noda di kaki tembok dan pot |
| Cahaya datar | Satu matahari rendah berwarna hangat, langit biru lembut, lalu kabut tipis makin jauh makin tebal | Gang pagi dan sore |
| Gerak kaku | Ada ancang-ancang sebelum bergerak, mulai dan berhenti pelan, mata pindah lebih dulu dari kepala, ada kedip | Semua tokoh |
| Gerak patah-patah | Motion blur, rana sekitar 0,42 gambar | Semua adegan bergerak |
| Render lama | Sampel sedikit (26 sampai 56), lalu bintik dihapus dengan meminjam gambar sebelum dan sesudahnya | Render film |
| Baru tahu salah setelah render selesai | Gambar ke-1, 5, 9, dst. dirender dulu, sisanya menyusul. Film kasar sudah bisa ditonton di seperempat jalan | Semua film |
| Render terputus | Gambar yang sudah jadi dilewati, dan tiap gambar dicek dari bagian hitam rusak | Semua film |
| Suara tidak pas | Suara dibuat dari data gerak yang sama, jadi langkah kaki jatuh di gambar yang tepat | Langkah kaki, pintu, motor |

## Waktu render
Pembuatnya mencatat sekitar 16 detik per gambar di Mac M3 Pro, atau 4 jam untuk 30 detik film. PC Baget tidak punya kartu grafis yang didukung Blender, dan tes 3D kita butuh sekitar 143 detik per gambar.
