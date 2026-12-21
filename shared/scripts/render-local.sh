#!/usr/bin/env bash
set -euo pipefail

DRY_RUN=0
if [[ "${1:-}" == "--dry-run" ]]; then
  DRY_RUN=1
fi

if [[ ! -f "render-bundle.json" ]]; then
  echo "ERROR: render-bundle.json tidak ditemukan. Jalankan dari folder proyek hasil ekstrak." >&2
  exit 1
fi

PY="$(command -v python3 || command -v python)"
echo "=== ANIMASI STUDIO — RENDER LOKAL (UNIX) ==="

DRY_RUN="$DRY_RUN" "$PY" - <<'EOF'
import hashlib, hmac, json, os, shlex, shutil, subprocess, sys
from pathlib import Path

ALLOWED_BINS = {"python", "python3", "node", "npm", "npx", "blender", "ffmpeg", "open", "xdg-open"}
dry = os.environ.get("DRY_RUN", "0") == "1"

# 1. Verifikasi sidecar integritas manifest sebelum eksekusi apa pun
raw_manifest = Path("render-bundle.json").read_bytes()
sidecar = Path("render-bundle.sha256")
if not sidecar.is_file():
    print("ERROR: render-bundle.sha256 tidak ditemukan. Bundle tidak terverifikasi.")
    sys.exit(1)

expected_sha = ""
expected_hmac = ""
for ln in sidecar.read_text(encoding="utf-8").splitlines():
    ln = ln.strip()
    if ln.startswith("sha256:"):
        expected_sha = ln.split(":", 1)[1].strip()
    elif ln.startswith("hmac-sha256:"):
        expected_hmac = ln.split(":", 1)[1].strip()
    elif ln and not expected_sha:
        expected_sha = ln.split()[0]

actual_sha = hashlib.sha256(raw_manifest).hexdigest()
if not expected_sha or not hmac.compare_digest(actual_sha, expected_sha):
    print("ERROR: SHA-256 render-bundle.json TIDAK COCOK. Eksekusi dibatalkan.")
    sys.exit(1)

if expected_hmac:
    key = os.environ.get("ANIMASI_BUNDLE_HMAC_KEY", "").strip()
    if not key:
        print("ERROR: Set ANIMASI_BUNDLE_HMAC_KEY untuk memverifikasi tanda tangan HMAC.")
        sys.exit(1)
    actual_hmac = hmac.new(key.encode("utf-8"), raw_manifest, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(actual_hmac, expected_hmac):
        print("ERROR: HMAC render-bundle.json TIDAK COCOK. Eksekusi dibatalkan.")
        sys.exit(1)

m = json.loads(raw_manifest.decode("utf-8"))
print(f"Proyek : {m['project_name']}")
print(f"Engine : {m['engine']}")
print(f"Target : {m['output_expectation']['resolution']} @ {m['output_expectation']['target_fps']} fps")

reqs = m.get("requirements", {})
missing = []
for tool in ("node", "ffmpeg", "blender"):
    if reqs.get(tool) and not shutil.which(tool):
        missing.append(tool)
if reqs.get("python") and not (shutil.which("python3") or shutil.which("python")):
    missing.append("python3")

if missing:
    print("ALAT BELUM TERPASANG:", ", ".join(missing))
    sys.exit(1)

if reqs.get("python") and os.path.isfile("bootstrap-deps.py"):
    py_exe = shutil.which("python3") or shutil.which("python")
    if dry:
        print("\n[DEP] (Dry-Run) Cek modul Python via bootstrap-deps.py:")
        subprocess.run([py_exe, "bootstrap-deps.py", "--tier", "both", "--check-only"])
    else:
        print("\n[DEP] Memastikan modul Python terpasang...")
        subprocess.run([py_exe, "bootstrap-deps.py", "--tier", "both"])

print("\n[Langkah Render]")
for step in m.get("render_steps", {}).get("unix", []):
    tokens = shlex.split(step)
    if not tokens:
        continue
    if tokens[0] == "open_html":
        target = tokens[1] if len(tokens) > 1 else "index.html"
        opener = "open" if shutil.which("open") else "xdg-open"
        print(f"  > {opener} {target}")
        if not dry and shutil.which(opener):
            subprocess.run([opener, target])
        continue
    if tokens[0] not in ALLOWED_BINS:
        print(f"DIBLOKIR (bukan executable allowlist): {tokens[0]}")
        sys.exit(1)
    print("  >", " ".join(tokens))
    if not dry:
        res = subprocess.run(tokens, shell=False)
        if res.returncode != 0:
            print(f"GAGAL pada langkah: {step} (exit {res.returncode})")
            sys.exit(res.returncode)

if dry:
    print("\n[DRY-RUN SELESAI] Tidak ada perintah render yang dijalankan.")
else:
    print(f"\n[RENDER LOKAL SELESAI] Periksa hasil di folder: {m['output_expectation']['output_dir']}")
EOF
