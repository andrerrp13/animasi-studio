# Referensi Mode Ringan 2D (Edisi Free)

## 1. `rid-2d-flat` (Edukasi Kartun 2 Tokoh)
- **Tokoh tetap:** pria berpeci hitam + baju koko putih, wanita berhijab pink + baju krem.
- **Palet:** outline gelap tebal, warna pastel, pil judul navy, kartu putih membulat, ikon di lingkaran kuning, centang hijau, balon kata.
- **Aturan adegan:** selang-seling tokoh, 1 ide per adegan, tipe adegan mengikuti isi (angka → kartu angka, sebab → grid ikon, akibat → daftar, tips → checklist, perbandingan → banding).
- **Lipsync & gerak:** mulut buka-tutup berdasarkan energi VO, elemen muncul pop/geser saat kata kunci diucapkan.

## 2. `stikman-2d-sinematik` (Cerita Stikman + Kamera)
- **Tokoh:** kepala bulat besar putih, badan garis berseragam/pakaian sederhana, lengan-kaki tipis, tangan bulatan.
- **Latar bersih:** komik pastel (kamar, kelas, taman, jalan, kantin, lapangan, ruang tamu, dll.) dalam 4 waktu (pagi/siang/sore/malam). **Jangan** tambah partikel/konfeti acak di latar.
- **Kamera virtual wajib berubah ≤ 4 detik:** push, pull, pan, tilt, tracking, whip-pan, punch-zoom, goyang, dutch angle, parallax. Minimal 1 reveal + 1 punch di klimaks.

## 3. `motion-explainer` (Nalarka — Durasi Dinamis)
- **Durasi:** mengikuti VO asli + ±1 dtk pembuka + ±1,5 dtk penutup, dibulatkan ke atas (tidak ada batas atas durasi).
- **Visual:** kinetic typography rapi + grafik/ikon bergerak + gambar pendukung user (jika ada).
- **Tanpa VO:** beri label jelas "draf bisu dengan estimasi 2,5 kata/detik".
- **Verifikasi:** bila user merender lokal, arahkan cek `ffprobe` (resolusi, 30 fps, H.264 + AAC, durasi tepat).
