# Matriks Sumber Referensi → Animasi Studio Unified (Free vs Pro)

Dokumen ini memetakan **9 folder referensi** (berisi **10 skill & template** + **2 ekstensi baru**) di `<folder-referensi>/Skill_Animasi_Claude` (yang tetap dibiarkan *read-only*) ke arsitektur plugin gabungan **Animasi Studio** yang terbagi menjadi **Edisi Free** dan **Edisi Pro/Berbayar**.

## 1. Audit Lengkap Sumber Asli

| # | Paket Sumber | Gaya & Fungsi Utama | Engine Teknis | Status Asli (Claude Free vs Pro) | Masuk Edisi |
|---|---|---|---|---|---|
| 1 | `rid-animations` | Edukasi kartun 2D flat 2 tokoh tetap (pria peci hitam + wanita hijab pink), infografis pastel, lipsync energi VO | Python + Pillow + numpy + FFmpeg | **Ramah Free** (ringan, tanpa GPU, tanpa Node, tanpa subagent) | **Free & Pro** |
| 2 | `stikman-cerita` | Cerita animasi 2D stikman (seragam SMP, 20 ekspresi, 40+ pose, 12 latar × 4 waktu), kamera virtual sinematik & panel komik | Python + Pillow + FFmpeg | **Ramah Free** (ringan, tanpa GPU, tanpa Node) | **Free & Pro** |
| 3 | `FREE ASSET/Skill/motion-graphics-by-nalarka.skill` | Explainer motion graphics dinamis mengikuti durasi VO tanpa batas, kinetic typography, analisis video referensi | Prompt/pipeline + renderer kode lokal (HTML/Remotion/FFmpeg) | **Ramah Free** (aturan produksi portabel) | **Free & Pro** |
| 4 | `FREE ASSET/PROMPT Konten Animasi Talking Head.docx` (+ 10 video ref Pinterest) | Prompt identity-lock 9:16 Talking Head + video lip-sync (Google Flow/image-to-video) | Template prompt + generator eksternal opsional | **Free (template)** / Opsional berbayar untuk Google Flow/Veo | **Free & Pro** (template di keduanya) |
| 5 | `anidoodle-main` | **32 gaya hand-drawn & 3D prosedural** murni kode, timelapse drawing, 21 vocabulary musik kode, 14 SFX, launch video, brand film, explainer, determinisme hash | Canvas-core + Three.js (`three-core`) + Playwright / HTML player / Remotion / Hyperframes | **Hybrid**: mode *single-still / HTML player offline* ramah Free; mode *full film + 3D + fresh-critic subagent + sound pack* butuh **Pro/API** | **Free (mode HTML ringan)** & **Pro (penuh)** |
| 6 | `lemo-opuscar-main` | **99 gaya film kode** (15 kategori) + custom style (`~/lemo-my-styles/`) + gaya `✦` berbasis image-gen | HTML/Canvas/Three.js + Blender (opsional) + FFmpeg | **Utama Pro/Berbayar** (`claude plugin marketplace`, README eksplisit merekomendasikan Claude Opus/Sonnet/Fable `effort high`, plus image-gen untuk gaya `✦`) | **Pro** (Free hanya katalog & saran gaya ringan) |
| 7 | `documentary` | Dokumenter kisah nyata **Arsip Noir** (meja arsip gelap satu ruang kontinu, foto Wikimedia Commons, peta historis, bukti berpin, stempel, caption) | Remotion + Python (`faster-whisper`, Pillow, scipy) + FFmpeg | **Utama Pro/Berbayar** (multi-tahap riset + build Remotion kompleks + QC still iteratif) | **Pro** |
| 8 | `3d-stickman` | Stickman 2D berkepala kacang (billboard) di dunia 3D bertinta, 14 ekspresi, 2K, sampai 10 menit | Three.js + Remotion + Python (`faster-whisper`, numpy, scipy) + GPU WebGL | **Utama Pro/Berbayar** (arsitektur multi-file Three.js/Remotion + QA + render 2K) | **Pro** |
| 9 | `robmotion-by-ridwan-tamami` | Video cerita 3D vertikal gaya game showcase avatar balok plastik berwajah stiker, 1080×1920@60 | Remotion + React Three Fiber + Three.js + GPU WebGL | **Utama Pro/Berbayar** (paket ±400 MB + Chrome headless ±170 MB + 45 shot kompleks) | **Pro** |
| 10 | `teknika-3d-v1` | Explainer teknik/sipil/mesin 3D *cutaway* (belah penampang, anotasi 3D menyala, palet `toska`/`siang`/`malam`/`kabut`, tanpa panel/judul atas) | Remotion + React Three Fiber + Three.js + GPU WebGL | **Utama Pro/Berbayar** (multi-shot 3D kamera kontinu + QA visual) | **Pro** |
| + | **Ekstensi Baru: `blender-3d`** | Pilihan 3D memakai **Blender** (modeling/animasi/cutaway/turntable nyata, render MP4 plate lalu opsional komposit Remotion) | Blender Python `bpy` headless (Free & Pro) + **Blender MCP** `localhost:9876` (Pro) | `bpy` skrip bisa dipakai di **Free**; **Blender MCP live** di **Pro** | **Free (`bpy` skrip)** & **Pro (MCP + komposit Remotion)** |
| + | **Ekstensi Baru: `vps-to-local`** | Tulis/generate kode animasi di VPS (hemat GPU/RAM), kemas otomatis menjadi `.zip` + `render-bundle.json` + `render-local.ps1/.sh`, kirim & render di komputer lokal | Python stdlib (`pack-for-local.py`) + PowerShell/Bash + SHA-256 | Tersedia di keduanya (paket otomatis penuh di Pro) | **Free & Pro** |

## 2. Mengapa Harus Dipisah Free vs Pro?

Banyak skill asli di folder referensi menuntut:
1. **Format plugin Claude Code** (`claude plugin marketplace add`, `.claude-plugin/plugin.json`, slash commands `/documentary`, `/teknika-3d-v1`, `/lemo-opuscar`) — fitur ini berada di ekosistem **Claude Code (Pro/Max/API)**.
2. **Orkestrasi berat & konteks panjang** — seperti `lemo-opuscar` (99 gaya + demo + treatment), `anidoodle` (*fresh critic subagent* 3 ronde), `3d-stickman`/`robmotion`/`teknika-3d` (multi-file React Three Fiber + iterasi still QA). Pada tier gratis, ini cepat habis kuota pesan dan gagal menjaga konsistensi.
3. **Koneksi MCP & tool eksternal** — misalnya **Blender MCP (`localhost:9876`)** atau generator gambar eksternal untuk gaya `✦` Lemo-Opuscar / Talking Head Google Flow.

Dengan memisahkannya menjadi dua plugin:
- **`animasi-studio-free`**: ringkas, hemat token, tanpa ketergantungan plugin marketplace/MCP/subagent berbayar. Bisa langsung ditempel atau dipasang di **Claude Free**, **Gemini Free**, **ChatGPT Free**, dan **DeepSeek Free**. Menghasilkan kode Python+Pillow, HTML5 Canvas offline, motion explainer, prompt talking head, atau skrip **Blender `bpy`** yang dirender lokal (bahkan dari VPS!).
- **`animasi-studio-pro`**: semua 11 mode produksi penuh dari seluruh 9 referensi + **Blender MCP live** + protokol *fresh-critic* QA + marketplace plugin + adapter API untuk **Claude Pro/API (termasuk Syncera)**, **Gemini Pro/CLI/Antigravity**, **GPT/Codex**, dan **DeepSeek V3/R1**.

## 3. Catatan Lisensi & Etika Sumber

- `anidoodle-main`: Apache-2.0 (Alex Greenshpun / 10x Company).
- `lemo-opuscar-main`: MIT AND CC-BY-NC-4.0 (Lemomo / LemoLab).
- `robmotion-by-ridwan-tamami`: kode milik Ridwan Tamami; Remotion mengikuti lisensi Remotion (gratis untuk individu & perusahaan kecil ≤ 3 karyawan); Plus Jakarta Sans (SIL OFL 1.1).
- `3d-stickman`, `documentary`, `teknika-3d-v1`, `rid-animations`, `stikman-cerita`, `motion-graphics-by-nalarka`: gunakan sebagai referensi arsitektur & gaya; **jangan memodifikasi folder referensi asli** dan jangan meniru karakter/aset bermerek.
- Semua aset foto, VO, dan musik wajib milik user atau berlisensi bebas (mis. Wikimedia Commons dengan kredit di `CREDITS.md`).
