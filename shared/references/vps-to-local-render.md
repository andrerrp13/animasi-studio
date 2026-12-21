# Alur VPS → Kirim Kode → Render Lokal

Gunakan alur ini ketika user menjalankan agen AI (Claude/Gemini/GPT/DeepSeek) di **VPS** atau cloud yang **tidak punya GPU / RAM terbatas**, lalu ingin merender video final (Remotion, Three.js, Playwright, Python+Pillow, atau **Blender**) di **PC/laptop lokal** dengan GPU penuh.

## Ringkasan Alur (4 Langkah)

```text
[VPS / Cloud Agent]
  1. Tulis naskah, storyboard, project.json, kode animasi (TSX/HTML/PY/bpy)
  2. Validasi sintaks & struktur (ringan, tanpa render berat)
  3. Kemas dengan pack-for-local.py -> <nama>-render-bundle.zip
        (berisi kode + render-bundle.json SHA-256 + render-local.ps1 + render-local.sh)
           │
           ▼  (scp / sftp / rsync / git / download link)
[Komputer Lokal User (Windows / Linux / macOS)]
  4. Ekstrak & jalankan render-local.ps1 (Windows) atau render-local.sh (Linux/macOS)
        -> otomatis cek alat -> install deps lokal -> render MP4 -> mux audio -14 LUFS -> laporan
```

## Perintah Praktis

### Di VPS (Kemas Proyek Menjadi Bundle Ringan)
```bash
python3 shared/scripts/pack-for-local.py \
  --project /path/to/proyek-animasi \
  --engine remotion_three_r3f \
  --out /path/to/dist/proyek-render-bundle.zip \
  --fps 30 \
  --resolution 1080x1920
```
Pilihan `--engine`:
- `python_pillow` (`rid-2d-flat`, `stikman-2d-sinematik`)
- `html_canvas_offline` (`motion-explainer`, `anidoodle-32` ringan)
- `playwright_canvas` (`anidoodle-32` penuh, `lemo-99`)
- `remotion_2d` (`documentary-noir`, `motion-explainer`)
- `remotion_three_r3f` (`3d-stickman`, `robmotion-3d`, `teknika-3d`)
- `blender_bpy` (skrip Blender 3D standalone)
- `hybrid_blender_remotion` (render plate Blender dulu, lalu komposit Remotion)

> `pack-for-local.py` otomatis **mengecualikan** `node_modules/`, `.venv/`, `__pycache__/`, `.git/`, `out/*.mp4`, sehingga ukuran zip sangat kecil (biasanya beberapa KB–beberapa MB saja) dan cepat dikirim!

### Transfer VPS → Lokal (Non-Interaktif)
Sesuai aturan SSH non-interaktif (`-o BatchMode=yes` dan `< /dev/null` agar agen tidak hang):
```powershell
# Dari PC lokal Windows mengambil bundle dari VPS:
scp -o BatchMode=yes user@vps:/path/to/dist/proyek-render-bundle.zip .\Downloads\
```
Atau jika menggunakan URL download / Git repo, cukup kirim path/tautannya.

### Di Komputer Lokal (Ekstrak & Render)
Windows (PowerShell):
```powershell
python shared/scripts/pack-for-local.py --unpack .\proyek-render-bundle.zip --dest .\render-kerja\proyek
cd .\render-kerja\proyek
.\render-local.ps1
```
Linux / macOS:
```bash
python3 shared/scripts/pack-for-local.py --unpack ./proyek-render-bundle.zip --dest ./render-kerja/proyek
cd ./render-kerja/proyek
bash ./render-local.sh
```

## Verifikasi Integritas
Saat `--unpack` dijalankan, script memverifikasi **checksum SHA-256** setiap file di dalam `render-bundle.json` untuk memastikan tidak ada kode yang rusak atau hilang selama transfer dari VPS.
