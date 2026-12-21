# Matriks Pemilihan Engine 3D (Edisi Pro)

| Kebutuhan | Pilihan Rekomendasi | Alasan |
|---|---|---|
| Cutaway teknik sipil/mesin dengan anotasi menyala & kamera kontinu | `teknika-3d` (R3F) atau `blender-3d` (`bpy`) | `teknika-3d` cepat & punya palet `toska`/`siang`/`malam`/`kabut`; pilih `blender-3d` jika butuh boolean mesh/material PBR lebih realistis. |
| Cerita komedi/sejarah karakter 2D bertinta di dunia 3D | `3d-stickman` (Three.js + Remotion) | Billboard 14 ekspresi siap pakai, outline tinta otomatis, ekspor 2K. |
| Aksi vertikal gaya game avatar balok cepat (60 fps) | `robmotion-3d` (R3F + Remotion) | Caption kuning 1 kata + goyang handheld + punch-zoom built-in. |
| Produk PBR, kaca, simulasi fisika/domino, cahaya studio, atau user memang minta Blender | **`blender-3d`** (`blender_mcp` live / `blender_bpy` headless) | Kualitas raytracing Cycles/EEVEE Next, kontrol penuh via Python `bpy` atau Blender MCP (`localhost:9876`), hasil plate dapat dikomposit ke Remotion. |

## Pilihan Bebas User
Agen **tidak boleh memaksakan** Three.js jika user meminta Blender, dan sebaliknya tidak boleh memaksa Blender jika PC user belum memasang Blender. Selalu cek `check-env.py` dan tawarkan alternatif yang siap jalan.
