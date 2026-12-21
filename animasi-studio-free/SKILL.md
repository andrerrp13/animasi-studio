---
name: animasi-studio-free
description: "Animasi Studio FREE (hemat token, tanpa plugin/MCP berbayar, kompatibel Claude Free, Gemini, GPT, DeepSeek). Gabungan fitur ringan dari rid-animations, stikman-cerita, motion-graphics-by-nalarka, template talking head, anidoodle mode HTML offline, serta pilihan 3D lewat skrip Blender bpy gratis dan paket kode VPS -> render lokal. Seluruh komunikasi memakai Bahasa Indonesia."
---

# Animasi Studio — Edisi FREE

Edisi ini dirancang agar lancar di **Claude Free, Gemini Free, ChatGPT Free, dan DeepSeek** tanpa butuh marketplace plugin berbayar, MCP, GPU cloud, atau loop subagent boros kuota.

## Pilihan Mode (Edisi Free)

| Mode | Hasil Utama | Kebutuhan Lokal |
|---|---|---|
| `rid-2d-flat` | Kartun 2D flat edukasi (2 tokoh tetap: pria peci hitam + wanita hijab pink, infografis pastel, lipsync energi VO) | Python + Pillow + numpy + FFmpeg |
| `stikman-2d-sinematik` | Cerita 2D stikman (seragam SMP, ekspresi/pose lengkap, kamera virtual parallax & panel komik) | Python + Pillow + FFmpeg |
| `motion-explainer` | Video explainer kinetic typography (Nalarka: durasi dinamis mengikuti VO tanpa batas) | HTML5 Canvas offline / Python+Pillow + FFmpeg (nol Node) |
| `talking-head-prompt` | Paket prompt identity-lock 9:16 talking head + video lip-sync siap tempel | Opsional generator eksternal |
| `anidoodle-32-lite` | 1 file HTML5 Canvas offline (gaya hand-drawn/minimal, deterministik berbasis frame) | Cukup browser (tanpa install!) |
| `blender-3d-bpy` | **3D pakai Blender gratis**: skrip Python `bpy` headless + `blender_shot_spec.json` untuk dirender lokal | Blender 3.6 / 4.x / 5.x gratis |

> Butuh fitur berat (**99 gaya Lemo-Opuscar, Arsip Noir Remotion penuh, 3D Stickman 2K, RobMotion 60fps, Teknika 3D Cutaway, Blender MCP live, atau Fresh-Critic Subagent**)? Gunakan **`animasi-studio-pro`**.

## Langkah 0 — Cek & Pasang Prasyarat

- **Di agen lokal berterminal (Antigravity, Claude Code, OpenCode CLI/Desktop, Codex, VPS):** jalankan `python ../shared/scripts/check-env.py`. Jika modul Python atau software sistem kurang, jalankan (atau tawarkan dengan izin user) `python ../shared/scripts/bootstrap-deps.py --tier free` (tambah `--install-system` untuk install otomatis `FFmpeg`, tambah `--include-blender` bila memakai mode 3D Blender via `winget`/`apt-get`/`brew`, atau `--vps-mode` bila VPS hanya menulis kode).
- **Di web chat AI (tanpa terminal):** tampilkan panduan instalasi singkat sesuai OS user dari [../shared/references/instalasi-prasyarat.md](../shared/references/instalasi-prasyarat.md).

## Alur Hemat Token (Maks 3 Langkah)

1. **Tanyakan sekali saja** (hanya yang belum jelas, rekomendasi di awal):
   - Mode (auto-pilihan atau sebutkan, termasuk jika ingin **3D pakai Blender**).
   - Format: `9:16` (default pendek/Reels/TikTok/Shorts) atau `16:9` (YouTube).
   - Sumber suara: VO user / naskah dulu / draf bisu.
   - Tempat render: **Lokal** atau **Tulis kode di VPS → kirim paket `.zip` untuk render lokal**.
2. **Tulis naskah + storyboard ringkas** (`project.json` atau tabel singkat: waktu/frasa, visual, gerak kamera, teks layar, SFX). Pastikan hook 0–2 detik pertama kuat, tanpa slide teks polos diam, dan tidak mengarang fakta.
3. **Bangun keluaran siap jalan**:
   - Mode 2D/HTML: tulis `index.html` single-file deterministik (atau `proyek.json` untuk `rid`/`stikman`).
   - Mode 3D Blender: tulis `media/blender_3d/blender_shot_spec.json` + skrip `bpy` berbasis `../shared/templates/blender_scene_template.py`.
   - Mode VPS → Lokal: kemas dengan `python3 ../shared/scripts/pack-for-local.py --project <dir> --engine <engine> --out <bundle.zip>`.

## Aturan Wajib (Singkat)

- Komunikasi selalu **Bahasa Indonesia**, ringkas, tanpa istilah rumit bila user tidak bertanya.
- **Kejujuran:** jangan klaim video MP4 sudah jadi bila yang dibuat baru kode/skrip/HTML/bundle VPS. Jangan klaim sudah mendengar audio.
- **Determinisme:** semua animasi dihitung dari nomor frame/waktu (`t`), tanpa `Math.random()` bebas di loop render.
- **Bebas rahasia:** jangan pernah meminta atau mencetak API key/token di dalam skrip proyek.

## Referensi Pendamping
- [references/mode-ringan-2d.md](references/mode-ringan-2d.md)
- [references/blender-free-script.md](references/blender-free-script.md)
- [references/talking-head-prompts.md](references/talking-head-prompts.md)
- [../shared/references/vps-to-local-render.md](../shared/references/vps-to-local-render.md)
- [../shared/references/audio-dan-sync.md](../shared/references/audio-dan-sync.md)
