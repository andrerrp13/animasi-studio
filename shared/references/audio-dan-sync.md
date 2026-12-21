# Standar Audio, Sinkronisasi VO, Musik & SFX

Gabungan aturan terbaik dari seluruh 9 referensi (`3d-stickman`, `anidoodle`, `documentary`, `lemo-opuscar`, `rid-animations`, `robmotion`, `stikman-cerita`, `teknika-3d-v1`, `motion-graphics-by-nalarka`).

## 1. Prioritas Sumber Suara
1. **VO rekaman sendiri / file user** (`.mp3`, `.wav`, `.m4a`) — selalu diutamakan; jangan pernah mengubah isi/kecepatan/kata VO user secara diam-diam.
2. **TTS lokal atau API pilihan user** (`edge_tts`, `elevenlabs`, `gemini_api`, `openai_tts`) — hanya bila user menyetujui atau meminta.
3. **Draf bisu** (`silent_draft`) — bila user ingin melihat visual lebih dulu; **wajib diberi label jelas "draf bisu, belum tersinkron dengan suara"**.

## 2. Pengukuran & Sinkron Kata
- **Ukur durasi asli dengan `ffprobe`**, jangan menebak dari jumlah kata.
- Rumus durasi explainer (Nalarka): `durasi_total = ceil(durasi_vo + 1.0 + 1.5)` (atau `durasi_vo + 0.05..1.0` untuk film naratif padat).
- Sinkron kata:
  - Offline presisi: `faster-whisper` (`small` atau `medium` bila kecocokan < 80%), mencocokkan ejaan dari naskah user.
  - Fallback ringan (Edisi Free): `ffmpeg silencedetect` + estimasi panjang kata/kalimat — **wajib jujur menyebut "sinkron kata perkiraan"**.
- Tag ekspresi TTS seperti `[...]`, judul `#`/`BAB`, atau catatan `((...))` dibersihkan sebelum alignment.
- Reaksi visual jatuh **0–3 frame sebelum** kata pemicunya (atau terikat pada frasa `at("kata")`, bukan angka detik tebakan).

## 3. Musik & SFX Orisinal
- Musik default dibuat lewat kode (synthesized / procedural / `anidoodle` 21 vocabulary) atau musik bebas lisensi milik user (`--musik`). Jangan mengambil lagu berhak cipta tanpa izin.
- **Ducking**: turunkan musik di bawah VO (sekitar −3 dB hingga −20 dB tergantung kepadatan, jaga VO selalu dominan).
- **SFX** hanya di perubahan nyata/momen penting (whoosh kamera, pop elemen, stempel, ketik, benturan; maksimal 1 riser + 1 impact besar per film dramatis).
- **Target Loudness**:
  - Shorts/Reels/TikTok/YouTube modern (`documentary`, `teknika-3d`, `robmotion`, `sarabakawa`): **−14 LUFS**, true peak ≤ **−1.5 dBTP** (limiter −1.2 dBTP).
  - Edukasi santai (`rid-animations`, `stikman-cerita`): **−16 LUFS**.

## 4. Aturan Kejujuran Audio (Wajib)
Agen AI teks **tidak dapat mendengar audio secara langsung**. Semua klaim mutu audio harus berbasis **pengukuran objektif** (`ffprobe`, `ebur128` LUFS, `silencedetect`, rasio kecocokan transkrip) dan selalu ajak user mendengarkan hasil akhirnya untuk koreksi bila perlu.
