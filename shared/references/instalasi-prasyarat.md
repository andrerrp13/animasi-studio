# Panduan Instalasi Prasyarat (Lokal, VPS & Web Chat AI)

## 1. Agen Lokal Berterminal (Antigravity, Claude Code, OpenCode CLI/Desktop, Codex, Gemini CLI)
Agen lokal **dapat memeriksa & memasang otomatis** prasyarat yang kurang:
```bash
# Cek kondisi lengkap
python shared/scripts/check-env.py

# Pasang otomatis modul Python saja (PIL, numpy, scipy, faster-whisper)
python shared/scripts/bootstrap-deps.py --tier both

# Pasang otomatis modul Python + software sistem (Node.js, FFmpeg, Blender bila kurang)
python shared/scripts/bootstrap-deps.py --tier both --install-system
```
> **Catatan Windows:** memakai `winget`. **macOS:** memakai `brew`. **Linux/VPS:** memakai `apt-get` (jika tidak memakai root/passwordless sudo, skrip otomatis mencetak perintah `sudo` siap salin tanpa menggantung).

## 2. VPS (Mode Ringan *Code-Only* vs Render Langsung)
- **VPS hanya menulis kode → render lokal:** tidak wajib memasang Blender/GPU/faster-whisper di VPS.
  ```bash
  bash install.sh both opencode --vps-mode   # atau claude | codex | agents | all
  ```
- **VPS ikut merender:** jalankan `bash install.sh both opencode --install-system`.

## 3. Web Chat AI (Tanpa Terminal: Claude.ai, ChatGPT, Gemini Web, DeepSeek Chat)
Karena web chat AI tidak memiliki akses terminal lokal, copy-paste perintah sesuai OS Anda:

- **Windows (PowerShell):**
  ```powershell
  winget install -e --id Python.Python.3.13
  winget install -e --id OpenJS.NodeJS.LTS
  winget install -e --id Gyan.FFmpeg
  winget install -e --id BlenderFoundation.Blender   # opsional (3D Blender)
  python -m pip install pillow numpy scipy faster-whisper
  ```
- **Ubuntu / Debian / VPS:**
  ```bash
  sudo apt-get update && sudo apt-get install -y python3 python3-pip ffmpeg nodejs npm
  sudo apt-get install -y blender                    # opsional (3D Blender)
  python3 -m pip install pillow numpy scipy faster-whisper
  ```
- **macOS (Homebrew):**
  ```bash
  brew install python node ffmpeg
  brew install --cask blender                        # opsional (3D Blender)
  python3 -m pip install pillow numpy scipy faster-whisper
  ```
