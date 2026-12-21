# Panduan Pilihan 3D: Three.js/R3F vs Blender 3D (`bpy` & MCP)

User **bebas memilih** engine 3D sesuai kebutuhan visual dan perangkat:

| Kriteria | Three.js / React Three Fiber (`3d-stickman`, `robmotion-3d`, `teknika-3d`) | Blender 3D — Skrip `bpy` Headless (`blender_bpy`) | Blender 3D — Live MCP + Komposit Remotion (`blender_mcp` / `hybrid_blender_remotion`) |
|---|---|---|---|
| Edisi | Pro (atau VPS → render lokal) | **Free & Pro** | Pro |
| Cocok untuk | Gaya kartun bertinta, avatar balok game, cutaway teknik prosedural cepat, integrasi langsung VO/caption | Produk PBR, pencahayaan realistis, domino/simulasi fisika, diorama clay/low-poly, render dari VPS → lokal | Eksplorasi scene interaktif dengan agen (Blender terbuka `localhost:9876`), revisi kamera cepat, lalu komposit VO/UI di Remotion |
| Butuh Blender terpasang? | Tidak (cukup Node + GPU WebGL/Chromium) | Ya (Blender 3.6 / 4.x / 5.x gratis) | Ya + addon `mcp-for-blender` aktif |
| Bisa dijalankan dari VPS? | Ya (tulis kode di VPS → render lokal) | Ya (tulis skrip `.py` + `blender_shot_spec.json` di VPS → render lokal dengan `blender --background --python ...`) | Render plate dilakukan lokal (di mesin yang menjalankan Blender) |

## 1. Mode `blender_bpy` (Gratis, Lintas OS, Cocok VPS → Lokal)

1. Agen menghasilkan:
   - `media/blender_3d/blender_shot_spec.json` (daftar shot, kamera, durasi, palet, gaya, resolusi, fps).
   - `media/blender_3d/shots/render_<shot_id>.py` (berbasis template `shared/templates/blender_scene_template.py`).
2. User menjalankan di komputer lokal (atau otomatis lewat `render-local.ps1` / `render-local.sh`):
   ```bash
   blender --background --python media/blender_3d/shots/render_shot_01.py -- --spec media/blender_3d/blender_shot_spec.json --shot shot_01 --out media/blender_3d/renders/shot_01/plate.mp4
   ```
3. Untuk kompatibilitas Blender 3.x / 4.x / 5.x:
   - Cek nama engine render (`BLENDER_EEVEE_NEXT` pada 4.2+/5.x, fallback `BLENDER_EEVEE` pada versi lama, atau `CYCLES`).
   - Pastikan path output absolut, codec `FFMPEG` / `H264` (atau PNG sequence lalu mux dengan `ffmpeg` bila build Blender tanpa ffmpeg).

## 2. Mode `blender_mcp` + `hybrid_blender_remotion` (Pro)

Sesuai konvensi workspace Saraba Kawa (`localhost:9876`):
1. Pastikan Blender terbuka dengan addon MCP aktif (`get_addon_status` / `get_scene_info`).
2. Bangun set/objek/kamera per shot via `execute_blender_code`, verifikasi visual dengan `look`.
3. Render setiap shot ke `media/blender_3d/renders/<shot_id>/plate.mp4`.
4. Daftarkan file plate di `media/blender_3d/manifest.json` (`blender_remotion_composite`).
5. Di Remotion, pakai `<Video src={staticFile(...)} />` sebagai `blender_plate_<shot_id>`, lalu lapisi VO, subtitle, label, dan SFX.

## 3. Aturan Keamanan Blender

- Jangan klaim render 3D sudah jadi sebelum file `.mp4` / `.png` benar-benar ada dan dicek dengan `ffprobe`.
- Jangan gunakan aset 3D bermerek/hak cipta tanpa izin user.
- Untuk simulasi/raytracing Cycles di laptop tanpa GPU kuat, tawarkan `BLENDER_EEVEE_NEXT` / `BLENDER_EEVEE` dengan 16–32 samples terlebih dahulu sebagai pratinjau cepat.
