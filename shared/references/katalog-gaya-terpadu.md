# Katalog Gaya & Mode Terpadu — Animasi Studio

Semua gaya dari 9 paket referensi digabung ke dalam **11 mode utama** dengan label **FREE** atau **PRO**.

| ID Mode | Nama & Gaya | Sumber Asal | Engine | Edisi | Rasio & Durasi Ideal |
|---|---|---|---|---|---|
| `rid-2d-flat` | Kartun 2D flat edukasi (2 tokoh tetap: pria peci hitam + wanita hijab pink, infografis pastel, lipsync energi) | `rid-animations` | `python_pillow` | FREE & PRO | 16:9 / 9:16, ≤ 5 mnt, 30 fps |
| `stikman-2d-sinematik` | Cerita 2D stikman (20 ekspresi, 40+ pose, 12 latar × 4 waktu, kamera virtual parallax & panel komik) | `stikman-cerita` | `python_pillow` | FREE & PRO | 16:9 / 9:16, ≤ 5 mnt, 30 fps |
| `motion-explainer` | Motion graphics explainer dinamis mengikuti durasi VO tanpa batas, kinetic typography, analisis video referensi | `motion-graphics-by-nalarka` | `html_canvas_offline` / `remotion_2d` | FREE & PRO | 16:9 / 9:16, bebas durasi, 30 fps |
| `talking-head-prompt` | Paket prompt identity-lock 9:16 talking head + video lip-sync (Google Flow / image-to-video / avatar lokal) | `FREE ASSET` docx | `prompt_only` | FREE & PRO | 9:16 (generator opsional) |
| `anidoodle-32` | **32 gaya hand-drawn & 3D prosedural** kode murni, timelapse drawing, musik kode 21 vocabulary, 14 SFX, launch/brand film | `anidoodle-main` | `html_canvas_offline` (Free) / `playwright_canvas` + `remotion_three_r3f` (Pro) | FREE (ringan) & PRO (penuh) | Bebas (1:1, 9:16, 16:9, 4:5, W×H) |
| `lemo-99` | **99 gaya film kode** dalam 15 kategori + custom style `~/lemo-my-styles/` + gaya `✦` berbasis image-gen | `lemo-opuscar-main` | `playwright_canvas` / `remotion_three_r3f` | PRO | Bebas |
| `documentary-noir` | Dokumenter kisah nyata **Arsip Noir** (meja arsip gelap kontinu, foto Wikimedia berpin, peta historis, stempel, caption) | `documentary` | `remotion_2d` | PRO | 9:16 / 16:9, 20 dtk–20 mnt, 30 fps |
| `3d-stickman` | Stickman 2D berkepala kacang (billboard) di dunia 3D bertinta, 14 ekspresi, blur lensa, 2K | `3d-stickman` | `remotion_three_r3f` | PRO | 9:16 (default) / 16:9, ≤ 10 mnt, 2K |
| `robmotion-3d` | Game showcase 3D vertikal avatar balok plastik berwajah stiker, caption kuning 1 kata, 60 fps | `robmotion-by-ridwan-tamami` | `remotion_three_r3f` | PRO | 9:16, 1080×1920@60 |
| `teknika-3d` | Explainer teknik/sipil/mesin 3D *cutaway* (belah penampang, anotasi menyala, palet `toska`/`siang`/`malam`/`kabut`) | `teknika-3d-v1` | `remotion_three_r3f` | PRO | 9:16 / 16:9, 25–90 dtk, 30/60 fps |
| `blender-3d` | **3D nyata via Blender** (modeling, PBR, cutaway, turntable, simulasi/domino, render plate MP4/PNG + opsional komposit Remotion) | Ekstensi baru + `sarabakawa-motion-3d-blender-bridge` | `blender_bpy` (Free & Pro) / `blender_mcp` + `hybrid_blender_remotion` (Pro) | FREE (`bpy`) & PRO (MCP + Remotion) | Bebas (1080p / 2K / 4K) |

## Ringkasan 32 Gaya `anidoodle-32`
Ballpoint, Broken colour, Chalkboard, Charcoal erasure, Coloured pencil, Crayon, Cut-paper collage, Cyanotype blueprint, Dream glaze, Embroidery, Flat vector, Folk-tale storybook, Ink & line-wash, Isometric, Low-poly 3D, Marker comic, Mid-century gouache, Newsprint halftone, Painted oil, Paper-craft, Pencil & watercolour, Pixel art, Risograph, Rubber-hose, Scratchboard, Single-line engraving, Stipple, Storybook, Sumi-e, Toy brick, Vintage scrapbook, Woodcut / ukiyo-e.

## Ringkasan 15 Kategori (99 Gaya) `lemo-99`
1. Edit & Documentary (8): Caption News, 1920s Newsreel, Live Countdown Split-screen, City Symphony, Visual Investigation, Constructivist Montage, Sports Telestrator, Broadcast News Package.
2. Painting & Illustration (5): Crayon Picture Book, Watercolor Brush, Impasto Oil Painting, Urban Sketch · Pen & Wash, Colored-Pencil Science Illustration.
3. Sketch & Board (7): One-line Drawing, Whiteboard Explainer, Chalkboard, Sketchnote, Stick-figure Explainer, Tablet Sketch Explainer, Marker on Paper.
4. Traditional Crafts (7): Chinese Ink Wash, Shadow Puppetry, Ukiyo-e, Red Paper-cut, Paper-cut Lightbox, Stained Glass, Gilded Illumination.
5. Print & Printmaking (8): Risograph Print, Halftone Dossier, Woodcut Print, Copperplate Engraving, Silkscreen Travel Poster, Scratchboard Long Take, Pop Art, Vintage Engraving Collage.
6. Graphic & Type (8): Swiss Motion Graphics, 60s Spy Title Sequence, Art Deco, Pictogram Motion, Bauhaus Shapes, Scale Zoom Explainer, Text Flash Cuts ✦, Silhouette Rhythm.
7. Line Diagrams (8): Blueprint, Isometric Infographic, Exploded Teardown, Line-Art Cutaway, Color-Coded Mechanism, Instruction Manual Art, Pen Plotter, Assembly-Line Diagram.
8. Cartoons (6): 1930s Rubber Hose Cartoon, 80s Cel Anime, Sci-Fi Sitcom Toon, Mid-century Cartoon, Comic History Cartoon ✦, Manga Panels ✦.
9. Games (4): 16-bit Pixel RPG, 2.5D Pixel Art, Microgame Frenzy, Rhythm Game Show.
10. Film & Tape (5): CRT ASCII Terminal, 1920s Silent Film, Liminal Found Footage, Scratch Film, Double Exposure.
11. Screens & Interfaces (6): Dark Tech Keynote, Mascot Screencast, Sci-fi Hologram HUD, Tabletop App Flythrough, Spreadsheet Film, 1-bit Dither.
12. Light & Lines (5): Circuit Board, Firefly Pointillism, Flow-field Wind Lines, Oscilloscope Math, Neon Tubes.
13. 3D & Miniature (8): Brick Toy, Paper Pop-up Book, Tilt-Shift Miniature, Low-poly Isometric Island, Glass Product Render, Memphis Diorama, Isometric People Scene, Crayon World 3D.
14. Instruments & Evidence (8): Satellite Briefing, Engineering Briefing Board, LiDAR Survey, Under the Microscope, Archive Light Table, Security X-ray, Radar Sweep Documentary, Thermal Camera.
15. Data & Maps (6): Data Storytelling, Projection-Mapped Model, Data Physicalization, Transit Map, 3D Map Explainer, Blob Simulation.

> Gaya bertanda `✦` membutuhkan generator gambar eksternal (API/aplikasi milik user). Tanpa generator gambar, tawarkan gaya kode murni yang terdekat.
