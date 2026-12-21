---
name: animasi-studio-pro
description: "Animasi Studio PRO / BERBAYAR: master skill gabungan penuh dari 9 referensi animasi (rid-animations, stikman-cerita, motion-graphics-by-nalarka, template talking head, anidoodle 32 gaya, lemo-opuscar 99 gaya, documentary Arsip Noir, 3d-stickman 2K, robmotion-3d 60fps, teknika-3d cutaway) + pilihan 3D Blender (MCP live & skrip bpy) + subagent fresh-critic QA + alur VPS -> kirim kode -> render lokal. Mendukung Claude Pro/API (termasuk Syncera), Gemini, GPT/Codex, dan DeepSeek. Komunikasi memakai Bahasa Indonesia."
---

# Animasi Studio — Edisi PRO / BERBAYAR

Master orkestrator produksi film & video animasi berbasis kode yang menyatukan **seluruh 11 mode produksi**, pilihan **3D Blender (MCP live / `bpy` headless / komposit Remotion)**, **fresh-critic QA**, serta **VPS → render lokal**.

> **Catatan Folder Referensi:** Semua engine/template asli berada secara *read-only* di `<folder-referensi>/Skill_Animasi_Claude/` (mis. `referensi/Skill_Animasi_Claude/` relatif terhadap workspace proyek; jangan diubah saat produksi, selalu salin ke folder proyek kerja baru).

## 0. Cek & Pasang Prasyarat Otomatis

- **Di agen lokal berterminal (Antigravity, Claude Code, OpenCode CLI/Desktop, Codex, VPS):** jalankan `python ../shared/scripts/check-env.py` di awal sesi. Bila ada prasyarat yang kurang, tawarkan/jalankan `python ../shared/scripts/bootstrap-deps.py --tier pro` (tambah `--install-system` untuk memasang otomatis `Node.js`, `FFmpeg`, & `Blender` via `winget`/`apt-get`/`brew`, atau `--vps-mode` bila VPS hanya menulis kode lalu kirim `.zip` ke lokal).
- **Di web chat AI (tanpa terminal):** pandu user memasang prasyarat sesuai OS memakai [../shared/references/instalasi-prasyarat.md](../shared/references/instalasi-prasyarat.md).

## 1. Mode Produksi Terpadu (11 Mode)

| Mode | Ciri Khas | Engine | Default Rasio |
|---|---|---|---|
| `rid-2d-flat` | Edukasi kartun 2 tokoh (peci + hijab), panel pastel, lipsync energi | `python_pillow` | 16:9 / 9:16 |
| `stikman-2d-sinematik` | Cerita 2D stikman, 20 ekspresi, 40+ pose, kamera parallax & panel komik | `python_pillow` | 16:9 / 9:16 |
| `motion-explainer` | Kinetic typography & explainer dinamis tanpa batas durasi (Nalarka) | `html_canvas_offline` / `remotion_2d` | Ikuti ref / 16:9 |
| `talking-head-prompt` | Paket prompt identity-lock 9:16 (Google Flow/Veo/avatar lokal) | `prompt_only` | 9:16 |
| `anidoodle-32` | 32 gaya hand-drawn/3D kode, timelapse, 21 vocabulary musik, 14 SFX, determinisme hash | `playwright_canvas` / `remotion_three_r3f` | Bebas |
| `lemo-99` | 99 gaya film kode (15 kategori) + custom style `~/lemo-my-styles/` + gaya `✦` | `playwright_canvas` / `remotion_three_r3f` | Bebas |
| `documentary-noir` | Arsip Noir kontinu, Wikimedia berpin, peta historis, label ketik, stempel | `remotion_2d` | ≤3 mnt: 9:16, >3 mnt: 16:9 |
| `3d-stickman` | Stickman 2D berkepala kacang (billboard) di dunia 3D bertinta, 2K, ≤10 mnt | `remotion_three_r3f` | 9:16 / 16:9 |
| `robmotion-3d` | Game showcase 3D avatar balok plastik, caption kuning 1 kata, 60 fps | `remotion_three_r3f` | 9:16 |
| `teknika-3d` | Explainer teknik/sipil/mesin 3D *cutaway*, anotasi menyala, palet `toska`/`siang`/`malam`/`kabut` | `remotion_three_r3f` | 9:16 / 16:9 |
| `blender-3d` | **3D nyata via Blender** (modeling, PBR, simulasi/fisika, cutaway, plate MP4 + opsional komposit Remotion) | `blender_bpy` / `blender_mcp` / `hybrid_blender_remotion` | Bebas |

## 2. Mode Masuk & Pengambilan Keputusan

- **Mode A (VO + naskah dilampirkan):** Anggap sebagai izin produksi penuh. Jangan tanya ulang gaya/durasi bila sudah jelas. Cek alat (`../shared/scripts/check-env.py`), proses VO, sync kata (`faster-whisper`), susun rencana shot, render QA still, lalu render final (atau kemas bundle bila target = `vps_pack_to_local`).
- **Mode B (Hanya topik / ide):** Tanyakan **sekali** hal yang belum jelas (mode visual termasuk opsi **3D Blender**, rasio, suara/VO, dan target render **Lokal vs VPS → kirim kode → render lokal**). Untuk `documentary-noir` / `lemo-99` / `anidoodle-32`, ikuti tahapan treatment/fakta sebelum membangun.

## 3. Pipeline Produksi Penuh (9 Tahap)

1. **Riset & Naskah / Fakta:** catat sumber untuk setiap fakta/angka/tanggal; jangan mengarang fakta atau memalsukan foto orang nyata.
2. **Pemilihan Engine & Target Render:**
   - Cek `references/3d-engines-matrix.md` bila user meminta 3D (user boleh memilih **Blender 3D** kapan saja!).
   - Jika berjalan di VPS tanpa GPU, otomatis aktifkan target `vps_pack_to_local` (`references/vps-orchestration.md`).
3. **Proyek Baru:** buat folder kerja terpisah (jangan menimpa proyek lama atau folder referensi).
4. **Audio & Sinkron Kata:** ukur durasi asli `ffprobe`, rapikan jeda alami (`vo.py`), jalankan `faster-whisper` (`align.py`), ikat semua aksi/kamera/SFX ke kata pemicu (0–3 frame sebelum kata).
5. **Treatment & Storyboard:** hook 0–2 detik pertama; satu dunia/ritme kamera yang variatif; rotasi tata letak; tanpa slide teks polos diam.
6. **Build & Look Still:** bangun kode deterministik (`useCurrentFrame` / `T` / `rng(seed)`), render lembar still QC (`sheet.jpg`), periksa keterbacaan/crop/margin/z-order.
7. **Fresh-Critic Review (Opsional Subagent):** jalankan `references/critic-review-protocol.md` (maks 3 ronde, catat di `ledger.md`).
8. **Render / Kemas Bundle VPS:**
   - Lokal: render MP4, mux musik orisinal + SFX + ducking, normalisasi **−14 LUFS** (atau −16 LUFS untuk `rid`/`stikman`), verifikasi `ffprobe` + ekstrak frame final.
   - VPS → Lokal: validasi sintaks, jalankan `python3 ../shared/scripts/pack-for-local.py --project <dir> --engine <engine> --out <bundle.zip>`, verifikasi SHA-256, dan kirim perintah transfer + `render-local.ps1` / `render-local.sh`.
9. **Serah Terima Jujur:** tampilkan lokasi file final (atau bundle VPS), durasi/resolusi/fps hasil ukur, keterbatasan jujur (tidak klaim mendengar audio), dan tawaran revisi singkat per detik/adegan.

## Referensi & Perintah
- [references/mode-penuh-routing.md](references/mode-penuh-routing.md)
- [references/3d-engines-matrix.md](references/3d-engines-matrix.md)
- [references/critic-review-protocol.md](references/critic-review-protocol.md)
- [references/vps-orchestration.md](references/vps-orchestration.md)
- Commands: `/animasi` ([commands/animasi.md](commands/animasi.md)), `/animasi-3d` ([commands/animasi-3d.md](commands/animasi-3d.md)), `/animasi-vps` ([commands/animasi-vps.md](commands/animasi-vps.md))
- Referensi bersama: [../shared/references/katalog-gaya-terpadu.md](../shared/references/katalog-gaya-terpadu.md), [../shared/references/blender-3d-guide.md](../shared/references/blender-3d-guide.md), [../shared/references/vps-to-local-render.md](../shared/references/vps-to-local-render.md)
