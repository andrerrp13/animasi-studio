# Adapter Claude Pro / API (`animasi-studio-pro`)

## Pemasangan di Claude Code (Pro / Max / API / Syncera)
```powershell
# Tambah marketplace lokal (pilih Free atau Pro):
claude plugin marketplace add ./plugins/animasi-studio
claude plugin install animasi-studio-pro@animasi-studio
```
Atau jalankan skrip `install.ps1` / `install.sh` untuk menyalin langsung ke `.claude/skills/`.

## Rekomendasi Pengaturan
- Model: **Claude Opus / Sonnet** (atau via gateway API seperti **Syncera** `https://api.syncera.id/anthropic`).
- Untuk mode kompleks (`lemo-99`, `anidoodle-32`, `3d-stickman`, `teknika-3d`), aktifkan reasoning/effort tinggi (`/effort high`).
- **Blender MCP:** jika aktif di `localhost:9876`, gunakan `execute_blender_code` + `look` untuk mode `blender-3d`.
- **CLI Runner (`adapters-sdk`):**
  ```powershell
  python plugins/animasi-studio/adapters-sdk/run_animasi_agent.py --provider claude --tier pro --mode teknika-3d --render-target vps-pack --brief "Cutaway 3D jembatan gantung 45 detik"
  ```
