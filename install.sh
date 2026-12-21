#!/usr/bin/env bash
set -euo pipefail

EDITION="both"          # free | pro | both
TARGET="claude"         # claude | codex | agents | opencode | hermes | all
WORKSPACE="$(pwd)"
SKIP_DEPS=0
INCLUDE_WHISPER=0
INSTALL_SYSTEM=0
VPS_MODE=0
POS=()

for arg in "$@"; do
  case "$arg" in
    --skip-deps) SKIP_DEPS=1 ;;
    --include-whisper) INCLUDE_WHISPER=1 ;;
    --install-system) INSTALL_SYSTEM=1 ;;
    --vps-mode) VPS_MODE=1 ;;
    --*) echo "Flag tidak dikenal: $arg" >&2; exit 1 ;;
    *) POS+=("$arg") ;;
  esac
done

if [[ "${#POS[@]}" -ge 1 ]]; then EDITION="${POS[0]}"; fi
if [[ "${#POS[@]}" -ge 2 ]]; then TARGET="${POS[1]}"; fi
if [[ "${#POS[@]}" -ge 3 ]]; then WORKSPACE="${POS[2]}"; fi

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

rewrite_shared_links() {
  local dst="$1"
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
  else
    # Fallback POSIX tanpa Python (GNU/BSD compatible dengan file temp)
    find "$dst" -path "$dst/shared" -prune -o -type f \( -name "*.md" -o -name "*.json" \) -print | while IFS= read -r f; do
      if grep -q '\.\./shared/' "$f"; then
        sed 's|\.\./shared/|shared/|g' "$f" > "${f}.tmp" && mv "${f}.tmp" "$f"
      fi
    done
  fi
}

for dir in "${TARGETS[@]}"; do
  mkdir -p "$dir"
  for ed in "${EDITIONS[@]}"; do
    dst="$dir/$ed"
    rm -rf "$dst"
    cp -R "$PLUGIN_ROOT/$ed" "$dst"
    cp -R "$PLUGIN_ROOT/shared" "$dst/shared"
    cp -R "$PLUGIN_ROOT/adapters-sdk" "$dst/adapters-sdk"
    find "$dst" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    rewrite_shared_links "$dst"
    echo "[OK] Installed $ed (portabel + shared/ + adapters-sdk/) -> $dst"
  done
done

# Cek & install otomatis prasyarat bila belum terpasang
if [[ "$SKIP_DEPS" -eq 0 ]]; then
  if [[ -n "$PY" ]]; then
    echo ""
    echo "[DEP] Memeriksa & memasang prasyarat yang belum terpasang..."
    EXTRA_ARGS=()
    if [[ "$INCLUDE_WHISPER" -eq 1 ]]; then EXTRA_ARGS+=(--include-whisper); fi
    if [[ "$INSTALL_SYSTEM" -eq 1 ]]; then EXTRA_ARGS+=(--install-system); fi
    if [[ "$VPS_MODE" -eq 1 ]]; then EXTRA_ARGS+=(--vps-mode); fi
    "$PY" "$PLUGIN_ROOT/shared/scripts/bootstrap-deps.py" --tier "$EDITION" "${EXTRA_ARGS[@]}" || \
      echo "[PERINGATAN] Sebagian prasyarat belum otomatis terpasang. Plugin tetap terpasang."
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
echo "Selesai! Opsi marketplace GitHub di Claude Code:"
echo "  claude plugin marketplace add andrerrp13/animasi-studio"
