# /animasi — Router Otomatis Animasi Studio Pro

Jalankan skill `animasi-studio-pro` untuk permintaan: `$ARGUMENTS`

1. Deteksi apakah user sudah melampirkan VO + naskah (Mode A: langsung bangun) atau baru topik (Mode B: tanya sekali untuk keputusan yang kosong).
2. Pilih mode terbaik dari 11 mode (`rid-2d-flat`, `stikman-2d-sinematik`, `motion-explainer`, `talking-head-prompt`, `anidoodle-32`, `lemo-99`, `documentary-noir`, `3d-stickman`, `robmotion-3d`, `teknika-3d`, atau `blender-3d`).
3. Hormati pilihan user bila ingin **3D pakai Blender** atau **tulis kode di VPS lalu render lokal**.
4. Cek lingkungan dengan `shared/scripts/check-env.py` sebelum menjanjikan render MP4.
