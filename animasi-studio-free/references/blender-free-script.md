# Mode `blender-3d-bpy` di Edisi Free (Gratis Tanpa MCP)

User **bisa memilih 3D memakai Blender** walaupun menggunakan Edisi Free (Claude Free / Gemini Free / ChatGPT Free / DeepSeek Free).

## Cara Kerja
1. AI membuat dua file ringan:
   - `media/blender_3d/blender_shot_spec.json` (berisi `width`, `height`, `fps`, `frame_start`, `frame_end`, `palette`, `shots`).
   - `media/blender_3d/shots/render_shot_01.py` (berbasis template `shared/templates/blender_scene_template.py`).
2. User menjalankan langsung di komputer lokal yang memiliki Blender gratis (3.6, 4.x, atau 5.x):
   ```powershell
   blender --background --python media\blender_3d\shots\render_shot_01.py -- --spec media\blender_3d\blender_shot_spec.json --shot shot_01 --out media\blender_3d\renders\shot_01\plate.mp4
   ```
3. Jika kode dibuat di VPS, kemas menggunakan `shared/scripts/pack-for-local.py --engine blender_bpy` lalu jalankan `.\render-local.ps1` di komputer lokal.

## Tips Hemat Waktu & Token
- Gunakan `BLENDER_EEVEE_NEXT` (Blender 4.2+/5.x) atau `BLENDER_EEVEE` (versi lama) dengan 16–32 samples untuk render cepat di laptop.
- Pakai `CYCLES` hanya jika user memang meminta kualitas photorealistic dan punya GPU.
- Selalu pisahkan data adegan di JSON agar user gampang mengedit warna/durasi/lensa tanpa meminta AI menulis ulang seluruh skrip.
