# Adapter Gemini Pro / CLI / Antigravity (`animasi-studio-pro`)

## Cara Pakai
- **Antigravity / Gemini CLI:** salin folder `animasi-studio-pro` ke `.agents/skills/` (atau jalankan `install.ps1 -Target agents`). Mendukung Blender MCP (`localhost:9876`) dan inspeksi multimodal screenshot `sheet.jpg`.
- **CLI Runner (`adapters-sdk`):**
  ```powershell
  $env:GEMINI_API_KEY="YOUR_KEY"
  python plugins/animasi-studio/adapters-sdk/run_animasi_agent.py --provider gemini --tier pro --mode documentary-noir --brief "Dokumenter 90 detik sejarah jalur rempah"
  ```
- **Model Disarankan:** Gemini Pro (arsitektur & treatment kompleks) atau Flash (iterasi cepat & QC hemat biaya).

## Kelebihan di Mode Pro
- Context window sangat besar: sanggup membaca seluruh `STYLE.md`, `TREATMENT.md`, dan kode `Film.tsx` sekaligus.
- Mendukung inspeksi gambar `out/qc/sheet.jpg` langsung sebagai critic visual.
