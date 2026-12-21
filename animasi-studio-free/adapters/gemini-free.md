# Adapter Gemini Free (`animasi-studio-free`)

## Cara Pakai di Gemini Web / Gems / AI Studio / API Gratis
- **Gemini Web / Gems:** buat Gem baru, tempel isi `../PROMPT-PORTABEL.md` di *Instructions*.
- **Google AI Studio:** tempel `../PROMPT-PORTABEL.md` di *System Instructions* (pilih model Flash terbaru agar cepat & hemat kuota).
- **CLI Runner Lokal (`adapters-sdk`):**
  ```powershell
  $env:GEMINI_API_KEY="YOUR_KEY"
  python plugins/animasi-studio/adapters-sdk/run_animasi_agent.py --provider gemini --tier free --mode motion-explainer --brief "Explainer 45 detik cara kerja panel surya"
  ```

## Kelebihan Gemini untuk Mode Free
- Context window besar: bisa menempel naskah panjang + beberapa file kode sekaligus untuk direvisi dalam 1 giliran.
- Bisa menganalisis screenshot hasil still lokal (`sheet.jpg`) jika diunggah untuk cek tata letak.
