# Adapter DeepSeek Pro / V3 / R1 (`animasi-studio-pro`)

## Cara Pakai via API (`adapters-sdk`)
```powershell
$env:DEEPSEEK_API_KEY="YOUR_KEY"
python plugins/animasi-studio/adapters-sdk/run_animasi_agent.py --provider deepseek --tier pro --mode blender-3d --render-target vps-pack --brief "Animasi cutaway 3D mesin piston di Blender"
```

## Panduan Khusus DeepSeek (R1 / V3)
- Gunakan **DeepSeek R1** untuk perencanaan shot rumit, logika matematika kamera 3D, dan debugging shader/fisika `bpy`.
- Gunakan **DeepSeek V3** (atau Chat) untuk menulis kode React/Remotion/Python cepat & murah.
- **Guardrail:** karena DeepSeek teks tidak bisa langsung melihat `sheet.jpg`, selalu jalankan tahap QC visual lewat user atau model multimodal (Gemini/Claude/GPT vision) sebelum render final 2K.
