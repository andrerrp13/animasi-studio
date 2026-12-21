# Animasi Studio — Suite Plugin Terpadu (Free & Pro + Multi-LLM + Blender 3D + VPS → Lokal)

Gabungan lengkap **9 folder referensi** (**10 skill & template** + **2 ekstensi baru**) di `<folder-referensi>/Skill_Animasi_Claude` menjadi **satu ekosistem plugin modular** yang:
1. **Terpisah menjadi 2 edisi jelas:**
   - **`animasi-studio-free/`** — Edisi FREE (hemat token, tanpa plugin/MCP berbayar, siap ditempel di Claude Free, Gemini Free, ChatGPT Free, DeepSeek Chat).
   - **`animasi-studio-pro/`** — Edisi PRO / BERBAYAR (seluruh 11 mode penuh + Blender MCP + subagent critic QA + slash commands `/animasi`, `/animasi-3d`, `/animasi-vps`).
2. **Pilihan 3D fleksibel (termasuk Blender):** user bebas memilih Three.js/R3F (`3d-stickman`, `robmotion-3d`, `teknika-3d`) **atau Blender 3D** (`bpy` headless gratis maupun Blender MCP live + komposit Remotion).
3. **Mendukung alur VPS → kirim kode → render lokal:** agen menulis kode ringan di VPS, mengemas dengan `pack-for-local.py` (`.zip` + SHA-256 + `render-local.ps1` / `render-local.sh`), lalu user merender di PC/laptop lokal.
4. **Lintas AI (bukan hanya Claude):** berjalan di **Claude, Gemini, GPT/Codex, dan DeepSeek** melalui adapter panduan + CLI runner `adapters-sdk/run_animasi_agent.py`.

## Struktur Folder
- `MATRIX-SUMBER-FITUR.md` — Peta audit lengkap semua 9 skill referensi asli & alasan pemisahan Free vs Pro.
- `animasi-studio-free/` — Plugin & prompt portabel Edisi FREE.
- `animasi-studio-pro/` — Plugin & marketplace Edisi PRO / BERBAYAR.
- `shared/` — Skema JSON, katalog 11 mode (termasuk 32 `anidoodle` & 99 `lemo-opuscar`), panduan Blender 3D, panduan VPS→lokal, template `blender_scene_template.py`, `check-env.py`, `pack-for-local.py`, `render-local.ps1/.sh`, dan `validate-plugin.py`.
- `adapters-sdk/` — CLI runner Python zero-dependency untuk Claude (termasuk Syncera), Gemini, GPT, dan DeepSeek.
- `install.ps1` / `install.sh` — Installer 1 perintah ke `.claude`, `.codex`, `.agents`, `.opencode`, dan `.hermes`.

## Quick Start

### 1. Cek Kesiapan Alat, Auto-Install Prasyarat & Validasi Suite
```powershell
# Agen lokal (Antigravity, Claude Code, OpenCode CLI/Desktop): cek & pasang modul Python
python plugins/animasi-studio/shared/scripts/bootstrap-deps.py --tier both

# Sekaligus pasang otomatis Node.js, FFmpeg, dan Blender bila belum ada (winget/apt-get/brew)
python plugins/animasi-studio/shared/scripts/bootstrap-deps.py --tier both --install-system

# Mode ringan VPS (hanya menulis kode, kirim .zip ke lokal)
python3 plugins/animasi-studio/shared/scripts/bootstrap-deps.py --vps-mode --check-only

# Panduan instalasi siap salin (cocok untuk web chat AI tanpa terminal)
python plugins/animasi-studio/shared/scripts/bootstrap-deps.py --print-guide

python plugins/animasi-studio/shared/scripts/check-env.py
python plugins/animasi-studio/shared/scripts/validate-plugin.py
```
> **Otomatis sesuai lingkungan:**
> - **Agen lokal berterminal (Antigravity / Claude Code / OpenCode CLI/Desktop):** [install.ps1](install.ps1) & [install.sh](install.sh) otomatis menjalankan `bootstrap-deps.py` (tambahkan `-InstallSystem` / `--install-system` untuk memasang software sistem, `-VpsMode` / `--vps-mode` untuk VPS code-only, atau `-SkipDeps` / `--skip-deps` untuk melewati). Setiap bundle VPS → lokal juga menyertakan `bootstrap-deps.py`.
> - **Web chat AI (tanpa terminal):** otomatis memandu perintah instalasi sesuai OS user lewat [shared/references/instalasi-prasyarat.md](shared/references/instalasi-prasyarat.md).

### 2. Pasang ke Claude Code (1 Marketplace Pribadi — Free atau Pro Terpisah)
```powershell
# Opsi A: Marketplace GitHub pribadi (cukup 1x add, pilih Free atau Pro)
claude plugin marketplace add <username-github>/animasi-studio
claude plugin install animasi-studio-free@animasi-studio   # atau animasi-studio-pro@animasi-studio

# Atau dari folder lokal:
claude plugin marketplace add ./plugins/animasi-studio

# Opsi B: Salin portabel ke folder skill proyek (pilih claude|codex|agents|opencode|hermes|all)
.\plugins\animasi-studio\install.ps1 -Edition both -Target claude
```

### Kredit & Lisensi Pihak Ketiga
Marketplace pribadi ini dikelola oleh **Andre Rivaldy** (`andrerevaldy@gmail.com`) dengan tetap mencantumkan seluruh kredit pembuat asli (termasuk **Lemo-Opuscar by Lemomo / LemoLab**, **anidoodle by Alex Greenshpun**, **RobMotion by Ridwan Tamami**, **Nalarka**, dan lainnya). Lihat [CREDITS.md](CREDITS.md), [NOTICE](NOTICE), dan [LICENSE](LICENSE).

### 3. Pakai di Gemini, GPT, atau DeepSeek
- **Web Chat Gratis:** salin isi [animasi-studio-free/PROMPT-PORTABEL.md](animasi-studio-free/PROMPT-PORTABEL.md).
- **Via API CLI:** lihat [adapters-sdk/README.md](adapters-sdk/README.md).

### 4. Alur VPS → Render Lokal
```bash
# Di VPS
python3 plugins/animasi-studio/shared/scripts/pack-for-local.py --project ./proyek-ku --engine auto --out ./proyek-bundle.zip

# Di PC Lokal (Windows)
python plugins/animasi-studio/shared/scripts/pack-for-local.py --unpack .\proyek-bundle.zip --dest .\render-ku
cd .\render-ku
.\render-local.ps1
```
