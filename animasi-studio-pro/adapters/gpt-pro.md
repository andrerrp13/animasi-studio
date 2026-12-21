# Adapter GPT / OpenAI Codex (`animasi-studio-pro`)

## Pemasangan di Codex CLI
Folder ini sudah menyertakan `.codex-plugin/plugin.json`. Jalankan `install.ps1 -Target codex` untuk menyalin ke `.codex/skills/`.

## Pemakaian via CLI Runner (`adapters-sdk`)
```powershell
$env:OPENAI_API_KEY="YOUR_KEY"
python plugins/animasi-studio/adapters-sdk/run_animasi_agent.py --provider gpt --tier pro --mode robmotion-3d --render-target vps-pack --brief "Kisah 3D avatar balok tentang pertempuran benteng"
```

## Catatan Kompatibilitas
- Kompatibel dengan endpoint OpenAI resmi maupun gateway *OpenAI-compatible* (atur `OPENAI_BASE_URL` bila memakai router seperti RouterKu/Syncera OpenAI endpoint `https://api.syncera.id/v1`).
- Untuk gaya `✦` di `lemo-99`, dapat dipasangkan dengan generator gambar terpisah milik user.
