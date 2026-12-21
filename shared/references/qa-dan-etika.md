# Gerbang QA, Determinisme, Lisensi & Etika

## 1. Gerbang Kualitas Wajib Sebelum Serah Terima
1. **Hook 0–2 detik pertama:** harus ada gerak & visual menarik (bukan layar kosong, hitam, atau logo statis).
2. **Anti-dead-air & anti-slide-polos:** tidak boleh video teks polos di atas grid/latar diam. Setiap detik ada perubahan visual bermakna; variasikan komposisi dan gerak kamera (jangan 3 shot beruntun identik).
3. **Determinisme:** animasi berbasis frame/waktu (`useCurrentFrame`, `T`, `rng(seed)`), **bukan** `Math.random()`, `Date.now()`, atau `useFrame` tidak terkontrol.
4. **Cek visual nyata (stills/sheet):** render lembar kontak still (`--stills` / `sheet.jpg`) dan periksa: teks tidak terpotong tepi, jarak antar label cukup, caption tidak menutupi wajah/objek penting (di 9:16 jaga objek utama di atas 70% tinggi layar).
5. **Verifikasi file MP4 final:** cek dengan `ffprobe` (resolusi, fps, jumlah frame, codec H.264 + AAC, stream audio ada, durasi sesuai VO/target, tidak ada black/freeze frames tak sengaja, loudness terukur).

## 2. Etika, Akurasi Fakta & Lisensi
- **Jangan mengarang fakta, tanggal, atau angka.** Tandai angka ilustratif/perkiraan sebagai contoh, dan catat sumber untuk fakta dokumenter/sejarah/lelucon faktual.
- **Jangan memalsukan foto/wajah orang nyata** dengan AI untuk dokumenter; gunakan foto berlisensi bebas (Wikimedia Commons + `CREDITS.md`) atau siluet generik.
- **Karakter & merek orisinal:** jangan menyalin logo, UI, atau karakter game/film bermerek. Untuk tokoh suci yang tidak boleh divisualisasikan, gunakan representasi simbolik (cahaya, kaligrafi abstrak, buku bersinar).
- **Lindungi folder referensi:** jangan pernah mengubah file di `<folder-referensi>/Skill_Animasi_Claude` saat memproduksi video.

## 3. Aturan Komunikasi & Pelaporan Jujur
- Gunakan **Bahasa Indonesia** yang ramah, jelas, dan ringkas untuk user kreator.
- **Jangan mengklaim MP4 selesai** bila file belum benar-benar dirender & diperiksa (termasuk pada mode `vps_pack_to_local`, nyatakan jelas: *"kode & paket render sudah siap dikirim, menunggu render lokal"*).
- **Jangan pernah mencetak isi API key/token** di chat atau log.
