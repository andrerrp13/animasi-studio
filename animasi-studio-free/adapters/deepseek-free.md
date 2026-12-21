# Adapter DeepSeek Free (`animasi-studio-free`)

## Cara Pakai di DeepSeek Chat / API
- **DeepSeek Web Chat:** tempel isi `../PROMPT-PORTABEL.md` di pesan pertama, lalu tulis brief animasi.
- **CLI Runner Lokal (`adapters-sdk`):**
  ```powershell
  $env:DEEPSEEK_API_KEY="YOUR_KEY"
  python plugins/animasi-studio/adapters-sdk/run_animasi_agent.py --provider deepseek --tier free --mode stikman-2d-sinematik --brief "Cerita 60 detik tentang disiplin belajar"
  ```

## Tips untuk DeepSeek
- DeepSeek sangat kuat menulis kode Python (`bpy` Blender, Pillow `rid`/`stikman`) dan Canvas JS deterministik dengan biaya sangat rendah.
- Selalu minta pengecekan akhir: *"pastikan tidak ada Math.random(), tidak ada placeholder, dan kompatibel Blender 3.6–5.x / Python 3.10+"*.
