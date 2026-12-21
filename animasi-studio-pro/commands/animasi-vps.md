# /animasi-vps — Generate di VPS, Kemas & Render di Komputer Lokal

Jalankan alur `vps_pack_to_local` pada `animasi-studio-pro` untuk: `$ARGUMENTS`

1. Bangun seluruh kode proyek animasi di VPS (naskah, `project.json`, TSX/HTML/PY/`bpy`) dan lakukan cek sintaks ringan saja (jangan memaksakan render GPU berat di VPS).
2. Kemas dengan:
   `python3 shared/scripts/pack-for-local.py --project <folder-proyek> --engine <engine|auto> --out <nama>-render-bundle.zip`
3. Beri tahu user:
   - Path file `.zip` & daftar file utama
   - Perintah `scp -o BatchMode=yes user@vps:<path> .` untuk mengambil ke lokal
   - Perintah ekstrak & verifikasi SHA-256 + `.\render-local.ps1` (Windows) atau `bash ./render-local.sh` (Linux/macOS).
4. Laporkan status dengan jujur: *paket kode siap dikirim, menunggu render lokal*.
