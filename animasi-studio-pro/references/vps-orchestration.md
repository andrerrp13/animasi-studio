# Orkestrasi VPS → Lokal (Edisi Pro)

Ketika agen berjalan di VPS (mis. headless Linux tanpa GPU atau RAM terbatas), hindari menjalankan render Remotion 2K / Three.js `swangle` / Blender Cycles langsung di VPS.

## Pola Eksekusi
1. **Di VPS (Build Kode Saja):**
   - Tulis seluruh sumber proyek (`src/`, `scripts/`, `media/blender_3d/`, `proyek.json`, `TREATMENT.md`, dll.).
   - Jalankan validasi ringan: `tsc --noEmit` (bila node_modules tersedia) atau `python3 -m py_compile` untuk skrip Python/`bpy`.
   - Kemas menjadi `.zip` ringan dengan `python3 shared/scripts/pack-for-local.py --project <dir> --engine <engine> --out <dir>/<slug>-bundle.zip --fps <fps> --resolution <WxH>`.
2. **Transfer ke Komputer Lokal:**
   - Gunakan perintah non-interaktif (`scp -o BatchMode=yes user@vps:<path> .`) atau tautan unduhan/Git.
   - Jangan pernah menggantung perintah `ssh` tanpa `< /dev/null`.
3. **Di Komputer Lokal (Render GPU):**
   - Ekstrak & verifikasi SHA-256: `python shared/scripts/pack-for-local.py --unpack <bundle.zip> --dest <folder>`.
   - Jalankan `.\render-local.ps1` (Windows) atau `bash ./render-local.sh` (Linux/macOS).
   - Untuk mode `hybrid_blender_remotion`, skrip otomatis merender plate Blender terlebih dahulu baru menjalankan komposit Remotion.
4. **Opsional Kirim Balik Preview:** jika user ingin AI melakukan QC visual final dari hasil render lokal, cukup kirim `out/qc/sheet.jpg` atau beberapa screenshot frame ke agen.
