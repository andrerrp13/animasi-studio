# Adapters SDK — Jalankan Animasi Studio dengan Claude, Gemini, GPT, & DeepSeek

Runner Python **tanpa library tambahan** (cukup Python stdlib) yang memuat otomatis skill **Free** atau **Pro**, panduan **Blender 3D**, dan panduan **VPS → Render Lokal**.

## Uji Tanpa Biaya Token (`--dry-run`)
```powershell
python run_animasi_agent.py --provider claude   --tier pro  --mode teknika-3d --render-target vps-pack --brief "Cutaway bendungan" --dry-run
python run_animasi_agent.py --provider gemini   --tier free --mode motion-explainer --brief "Cara kerja QRIS" --dry-run
python run_animasi_agent.py --provider gpt      --tier pro  --mode robmotion-3d --brief "Pertempuran benteng" --dry-run
python run_animasi_agent.py --provider deepseek --tier free --mode blender-3d --render-target vps-pack --brief "Turntable 3D" --dry-run
```

## Environment Variable (Jangan Pernah Hardcode API Key!)
- **Claude (resmi atau Syncera):** `ANTHROPIC_API_KEY` atau `ANTHROPIC_AUTH_TOKEN` (+ opsional `ANTHROPIC_BASE_URL=https://api.syncera.id/anthropic`)
- **Gemini:** `GEMINI_API_KEY`
- **GPT / OpenAI-compatible:** `OPENAI_API_KEY` (+ opsional `OPENAI_BASE_URL`)
- **DeepSeek:** `DEEPSEEK_API_KEY` (+ opsional `DEEPSEEK_BASE_URL`)
