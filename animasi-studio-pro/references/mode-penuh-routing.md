# Pohon Keputusan & Routing 11 Mode Penuh (Edisi Pro)

| Kebutuhan / Kata Kunci User | Mode Terpilih | Folder Referensi Asal (`Skill_Animasi_Claude/`) |
|---|---|---|
| Edukasi kartun 2 tokoh muslim (peci + hijab), pastel | `rid-2d-flat` | `rid-animations/` |
| Cerita harian/moral stikman, sekolah, kamera sinematik | `stikman-2d-sinematik` | `stikman-cerita/` |
| Motion graphics explainer, kinetic type, ikut durasi VO bebas | `motion-explainer` | `FREE ASSET/Skill/motion-graphics-by-nalarka.skill` |
| Talking head vertikal 9:16 foto sendiri / Google Flow | `talking-head-prompt` | `FREE ASSET/PROMPT Konten Animasi Talking Head.docx` |
| Hand-drawn, timelapse menggambar sendiri, 32 gaya artistik, launch/brand film | `anidoodle-32` | `anidoodle-main/` |
| 99 gaya film kode unik (ukiyo-e, cyberpunk, neon, CRT, LiDAR, data map, dll.) | `lemo-99` | `lemo-opuscar-main/` |
| Dokumenter sejarah, kriminal, misteri, Arsip Noir, peta historis | `documentary-noir` | `documentary/` |
| Cerita sejarah/sains stickman kartun di dunia 3D bertinta 2K | `3d-stickman` | `3d-stickman/` |
| Game showcase 3D vertikal avatar balok plastik 60 fps | `robmotion-3d` | `robmotion-by-ridwan-tamami/` |
| Cutaway 3D infrastruktur/teknik/mesin (bendungan, jalan tol, mesin) | `teknika-3d` | `teknika-3d-v1/` |
| user menyebut **Blender**, PBR realistis, domino/fisika, diorama clay, MCP 3D | `blender-3d` | Ekstensi baru + `shared/templates/blender_scene_template.py` |

## Kombinasi yang Didukung
- `blender-3d` + `remotion` → `hybrid_blender_remotion` (render plate 3D di Blender, komposit VO + subtitle + label di Remotion).
- Semua mode di atas + **VPS → Lokal** → `vps_pack_to_local` (`shared/scripts/pack-for-local.py`).
