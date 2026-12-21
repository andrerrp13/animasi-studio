# Adapter GPT / ChatGPT Free (`animasi-studio-free`)

## Cara Pakai di ChatGPT Free / Codex
- **ChatGPT Web:** buka *Settings → Personalization → Custom Instructions* (atau awal chat), tempel isi `../PROMPT-PORTABEL.md`.
- **CLI Runner Lokal (`adapters-sdk`):**
  ```powershell
  $env:OPENAI_API_KEY="YOUR_KEY"
  python plugins/animasi-studio/adapters-sdk/run_animasi_agent.py --provider gpt --tier free --mode blender-3d --render-target vps-pack --brief "Animasi 3D turbin air cutaway 12 detik"
  ```

## Tips Pemakaian
- Untuk kode `index.html` atau `bpy` yang panjang, minta output dalam satu blok kode lengkap tanpa potongan `...`.
- Jika ingin render dari VPS, tambahkan kalimat: *"sertakan struktur folder dan perintah pack-for-local.py"*.
