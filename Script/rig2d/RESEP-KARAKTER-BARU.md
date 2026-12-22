# Resep: membuat karakter lain berjalan (rig 2D)

Contoh yang sudah jadi: Bu Yati. Mesin geraknya (`jalan.py`) dipakai ulang. Yang dibuat baru untuk tiap karakter hanya potongan badan dan titik sendi.

## Bahan
Lembar karakter di `01-Karakter/<Nama>/1-gambar/` (susunannya sama untuk semua: baris atas badan, baris bawah kepala besar).

## Langkah
1. Potong tampak samping, balik supaya menghadap kanan, beri kisi ukur 10 px, lalu catat titik sendi.
2. Salin `potong_bu_yati.py` menjadi `potong_<nama>.py`. Ganti: `SUMBER`, `KE`, kotak potong, garis `LENGAN` dan `KAKI`, garis bawah rok/celana, kotak kepala besar, dan isi `rangka.json`.
   - Kain di balik tangan diambil dari tampak belakang, lalu terangnya disamakan.
   - Wajah diambil dari kepala besar (ukuran dan posisinya dicocokkan otomatis).
3. Jalankan, lalu lihat gambar periksanya: `python potong_<nama>.py cek.png`
4. Periksa pose (geser telapak harus 0): set `RIG` ke folder `3-rig/2d/` karakter itu, lalu `python cek_pose.py pose.png`
5. Cek beberapa bingkai kecil: `python jalan.py film <latar.png> cek.png 2 60,170,290`
6. Render sekali: `python jalan.py film <latar.png> hasil.mp4`

## Angka di jalan.py yang mengikuti Bu Yati
Titik tengah badan (93), daerah rok (mulai y 362), pusat goyangan dada/perut/sanggul di `peta_tubuh`, dan `TANAH`. Sesuaikan untuk tubuh yang bentuknya berbeda.

## Tingkat kesulitan
- Lebih mudah (kaki tertutup kain): Bu Maya, Pak Darmo, Mpok Oneng.
- Paha dan lutut terlihat: Joko, Joni, Romi, Samsul, Bang Usman. Mesinnya sudah ada di `sisi.py` (contoh: Alin).

## Cepat atau lambat
`PUTAR` = jumlah bingkai per dua langkah (60 per detik). Kecil = cepat. Bu Yati marah: 52. Santai: sekitar 80.
Biarkan `MAJU` di angka bulat (4) supaya gerakannya tetap mulus.

## Karakter bercelana (contoh: Alin)
`potong_alin.py` memotong badan samping dengan paha dan betis terpisah. `sisi.py` berisi jalan dengan lutut, gerak tangan, kedip, dan mulut samping. `potong2d.py` berisi alat potong yang dipakai bersama (menghapus putih di sela rambut dan tangan).

## Wajah close-up (bicara dan ekspresi)
1. `python potong_depan.py <Nama> cek.png` memotong tampak depan. Tambahkan ukuran karakter baru di bagian atas file itu.
2. `wajah.py` menggerakkan wajah: bentuk mulut per huruf, senyum, alis, kedip, lirikan, tengok, napas. Tambahkan letak mata, alis, dan garis bibir karakter baru di sana.
3. Periksa lembar ekspresi: `python wajah.py cek.png`

## Film
`film_short.py` menyusun adegan, zoom masuk/keluar, geser cepat, dan akting yang menempel ke waktu kata. `cepat.py` menyimpan gambar yang sudah diperbesar supaya render tidak lama.
