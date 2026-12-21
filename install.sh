#!/usr/bin/env bash
set -euo pipefail

EDITION="${1:-both}"     # free | pro | both
TARGET="${2:-claude}"     # claude | codex | agents | opencode | hermes | all
WORKSPACE="$(pwd)"
SKIP_DEPS=0
INCLUDE_WHISPER=0
INSTALL_SYSTEM=0
VPS_MODE=0

# Argumen ke-3 jika bukan flag adalah path workspace
if [[ $# -ge 3 && "$3" != --* ]]; then
  WORKSPACE="$3"
fi

for arg in "$@"; do
  case "$arg" in
    --skip-deps) SKIP_DEPS=1 ;;
    --include-whisper) INCLUDE_WHISPER=1 ;;
    --install-system) INSTALL_SYSTEM=1 ;;
    --vps-mode) VPS_MODE=1 ;;
  esac
done

PLUGIN_ROOT="$(cd "$(dirname "$0")" && pwd)"

case "$EDITION" in
  free) EDITIONS=("animasi-studio-free") ;;
  pro)  EDITIONS=("animasi-studio-pro") ;;
  both) EDITIONS=("animasi-studio-free" "animasi-studio-pro") ;;
  *) echo "Edition harus: free | pro | both" >&2; exit 1 ;;
esac

TARGETS=()
case "$TARGET" in
  claude)   TARGETS=("$WORKSPACE/.claude/skills") ;;
  codex)    TARGETS=("$WORKSPACE/.codex/skills") ;;
  agents)   TARGETS=("$WORKSPACE/.agents/skills") ;;
  opencode) TARGETS=("$WORKSPACE/.opencode/skills") ;;
  hermes)   TARGETS=("$WORKSPACE/.hermes/skills") ;;
  all)
    TARGETS=(
      "$WORKSPACE/.claude/skills"
      "$WORKSPACE/.codex/skills"
      "$WORKSPACE/.agents/skills"
      "$WORKSPACE/.opencode/skills"
      "$WORKSPACE/.hermes/skills"
    )
    ;;
  *) echo "Target harus: claude | codex | agents | opencode | hermes | all" >&2; exit 1 ;;
esac

PY="$(command -v python3 || command -v python || true)"

for dir in "${TARGETS[@]}"; do
  mkdir -p "$dir"
  for ed in "${EDITIONS[@]}"; do
    dst="$dir/$ed"
    rm -rf "$dst"
    cp -R "$PLUGIN_ROOT/$ed" "$dst"
    cp -R "$PLUGIN_ROOT/shared" "$dst/shared"
    cp -R "$PLUGIN_ROOT/adapters-sdk" "$dst/adapters-sdk"
    find "$dst" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

    # Sesuaikan referensi relatif '../shared/' -> 'shared/' HANYA di salinan ter-install
    if [[ -n "$PY" ]]; then
      DST_DIR="$dst" "$PY" - <<'PYEOF'
import os
from pathlib import Path
dst = Path(os.environ["DST_DIR"])
for p in dst.rglob("*"):
    if not p.is_file() or p.suffix.lower() not in {".md", ".json"}:
        continue
    if "shared" in p.relative_to(dst).parts:
        continue
    txt = p.read_text(encoding="utf-8")
    if "../shared/" in txt:
        p.write_text(txt.replace("../shared/", "shared/"), encoding="utf-8")
PYEOF
    fi
    echo "[OK] Installed $ed (portabel + shared/ + adapters-sdk/) -> $dst"
  done
done

# Cek & install otomatis modul Python bila belum terpasang
if [[ "$SKIP_DEPS" -eq 0 ]]; then
  if [[ -n "$PY" ]]; then
    echo ""
    echo "[DEP] Memeriksa & memasang modul Python yang belum terpasang..."
    EXTRA_ARGS=()
    if [[ "$INCLUDE_WHISPER" -eq 1 ]]; then EXTRA_ARGS+=(--include-whisper); fi
    if [[ "$INSTALL_SYSTEM" -eq 1 ]]; then EXTRA_ARGS+=(--install-system); fi
    if [[ "$VPS_MODE" -eq 1 ]]; then EXTRA_ARGS+=(--vps-mode); fi
    "$PY" "$PLUGIN_ROOT/shared/scripts/bootstrap-deps.py" --tier "$EDITION" "${EXTRA_ARGS[@]}" || \
      echo "[PERINGATAN] Sebagian modul Python belum berhasil dipasang. Plugin tetap terpasang."
    echo ""
    echo "[ENV] Ringkasan kesiapan alat lokal:"
    "$PY" "$PLUGIN_ROOT/shared/scripts/check-env.py" || true
  else
    echo "[PERINGATAN] python3/python tidak ditemukan di PATH. Pasang Python 3.10+ lalu jalankan bootstrap-deps.py."
  fi
else
  echo "[DEP] Dilewati (--skip-deps)."
fi

echo ""
echo "Selesai! Opsi marketplace lokal di Claude Code:"
echo "  claude plugin marketplace add \"$PLUGIN_ROOT\""
