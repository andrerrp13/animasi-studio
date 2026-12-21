#!/usr/bin/env python3
"""Kemas proyek animasi dari VPS menjadi bundle .zip ringan + verifikasi SHA-256/HMAC untuk render lokal.

Contoh kemas di VPS:
  python3 pack-for-local.py --project ./proyek-saya --engine remotion_three_r3f --out ./dist/proyek-bundle.zip

Contoh ekstrak + verifikasi di komputer lokal:
  python3 pack-for-local.py --unpack ./proyek-bundle.zip --dest ./render-kerja/proyek
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import platform
import zipfile
from datetime import datetime, timezone
from pathlib import Path

EXCLUDE_DIRS = {
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    ".git",
    ".cache",
    ".remotion",
    "tmp",
}
EXCLUDE_EXTS = {".pyc", ".pyo", ".tmp"}
SUPPORTED_ENGINES = {
    "python_pillow",
    "html_canvas_offline",
    "playwright_canvas",
    "remotion_2d",
    "remotion_three_r3f",
    "blender_bpy",
    "hybrid_blender_remotion",
}

ENGINE_REQS = {
    "python_pillow": {"node": False, "python": True, "ffmpeg": True, "blender": False, "gpu_recommended": False},
    "html_canvas_offline": {"node": False, "python": False, "ffmpeg": False, "blender": False, "gpu_recommended": False},
    "playwright_canvas": {"node": True, "python": False, "ffmpeg": True, "blender": False, "gpu_recommended": False},
    "remotion_2d": {"node": True, "python": True, "ffmpeg": True, "blender": False, "gpu_recommended": False},
    "remotion_three_r3f": {"node": True, "python": True, "ffmpeg": True, "blender": False, "gpu_recommended": True},
    "blender_bpy": {"node": False, "python": True, "ffmpeg": True, "blender": True, "gpu_recommended": True},
    "hybrid_blender_remotion": {"node": True, "python": True, "ffmpeg": True, "blender": True, "gpu_recommended": True},
}

ENGINE_STEPS = {
    "python_pillow": {
        "windows": ["python scripts/render.py .", "python scripts/audio.py ."],
        "unix": ["python3 scripts/render.py .", "python3 scripts/audio.py ."],
    },
    "html_canvas_offline": {
        "windows": ["open_html index.html"],
        "unix": ["open_html index.html"],
    },
    "playwright_canvas": {
        "windows": ["npm install", "npx playwright-core install chromium", "node tools/render.mjs"],
        "unix": ["npm install", "npx playwright-core install chromium", "node tools/render.mjs"],
    },
    "remotion_2d": {
        "windows": ["npm install", "node tools/render.mjs"],
        "unix": ["npm install", "node tools/render.mjs"],
    },
    "remotion_three_r3f": {
        "windows": ["npm install", "node scripts/render.mjs out/final.mp4"],
        "unix": ["npm install", "node scripts/render.mjs out/final.mp4"],
    },
    "blender_bpy": {
        "windows": ["blender --background --python media/blender_3d/shots/render_shot_01.py -- --spec media/blender_3d/blender_shot_spec.json --shot shot_01 --out media/blender_3d/renders/shot_01/plate.mp4"],
        "unix": ["blender --background --python media/blender_3d/shots/render_shot_01.py -- --spec media/blender_3d/blender_shot_spec.json --shot shot_01 --out media/blender_3d/renders/shot_01/plate.mp4"],
    },
    "hybrid_blender_remotion": {
        "windows": [
            "blender --background --python media/blender_3d/shots/render_shot_01.py -- --spec media/blender_3d/blender_shot_spec.json --shot shot_01 --out media/blender_3d/renders/shot_01/plate.mp4",
            "npm install",
            "node scripts/render.mjs out/final.mp4",
        ],
        "unix": [
            "blender --background --python media/blender_3d/shots/render_shot_01.py -- --spec media/blender_3d/blender_shot_spec.json --shot shot_01 --out media/blender_3d/renders/shot_01/plate.mp4",
            "npm install",
            "node scripts/render.mjs out/final.mp4",
        ],
    },
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_hmac(data: bytes, key: str) -> str:
    return hmac.new(key.encode("utf-8"), data, hashlib.sha256).hexdigest()


def should_skip(rel: Path, include_media_out: bool) -> bool:
    for part in rel.parts:
        if part in EXCLUDE_DIRS:
            return True
    if not include_media_out and rel.parts and rel.parts[0] == "out" and rel.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm"}:
        return True
    if rel.suffix.lower() in EXCLUDE_EXTS:
        return True
    return False


def detect_engine(project_dir: Path) -> str:
    pkg = project_dir / "package.json"
    pkg_text = pkg.read_text(encoding="utf-8", errors="ignore").lower() if pkg.exists() else ""
    has_remotion = '"remotion"' in pkg_text or "@remotion/" in pkg_text
    has_blender = (project_dir / "media" / "blender_3d" / "blender_shot_spec.json").exists()

    if has_blender and has_remotion:
        return "hybrid_blender_remotion"
    if has_blender:
        return "blender_bpy"
    if pkg.exists():
        if has_remotion and ("three" in pkg_text or "@react-three" in pkg_text):
            return "remotion_three_r3f"
        if has_remotion:
            return "remotion_2d"
        if "playwright" in pkg_text:
            return "playwright_canvas"
    if (project_dir / "proyek.json").exists():
        return "python_pillow"
    if (project_dir / "index.html").exists():
        return "html_canvas_offline"
    return "python_pillow"


def verify_manifest_sidecar(dest: Path) -> tuple[bool, str]:
    manifest_path = dest / "render-bundle.json"
    sidecar_path = dest / "render-bundle.sha256"
    if not manifest_path.is_file():
        return False, "render-bundle.json tidak ditemukan"
    if not sidecar_path.is_file():
        return False, "render-bundle.sha256 tidak ditemukan"

    raw = manifest_path.read_bytes()
    actual_sha = sha256_bytes(raw)
    lines = [ln.strip() for ln in sidecar_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    expected_sha = ""
    expected_hmac = ""
    for ln in lines:
        if ln.startswith("sha256:"):
            expected_sha = ln.split(":", 1)[1].strip()
        elif ln.startswith("hmac-sha256:"):
            expected_hmac = ln.split(":", 1)[1].strip()
        elif not expected_sha:
            expected_sha = ln.split()[0]

    if not expected_sha or not hmac.compare_digest(actual_sha, expected_sha):
        return False, "SHA-256 render-bundle.json TIDAK COCOK (manifest mungkin telah diubah!)"

    hmac_key = os.environ.get("ANIMASI_BUNDLE_HMAC_KEY", "").strip()
    if expected_hmac:
        if not hmac_key:
            return False, "Bundle memiliki tanda tangan HMAC; set ANIMASI_BUNDLE_HMAC_KEY untuk memverifikasi."
        if not hmac.compare_digest(compute_hmac(raw, hmac_key), expected_hmac):
            return False, "HMAC render-bundle.json TIDAK COCOK!"
    return True, "OK"


def pack_project(args: argparse.Namespace) -> int:
    project_dir = Path(args.project).resolve()
    if not project_dir.is_dir():
        raise SystemExit(f"Folder proyek tidak ditemukan: {project_dir}")

    engine = args.engine if args.engine != "auto" else detect_engine(project_dir)
    if engine not in SUPPORTED_ENGINES:
        raise SystemExit(f"Engine tidak didukung: {engine}")

    out_zip = Path(args.out).resolve()
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    script_dir = Path(__file__).resolve().parent
    files_manifest = []

    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(project_dir):
            dirs[:] = sorted(d for d in dirs if d not in EXCLUDE_DIRS)
            for fname in sorted(files):
                fpath = Path(root) / fname
                if fpath.resolve() == out_zip:
                    continue
                rel = fpath.relative_to(project_dir)
                if should_skip(rel, args.include_videos):
                    continue
                rel_posix = rel.as_posix()
                zf.write(fpath, arcname=rel_posix)
                files_manifest.append(
                    {"path": rel_posix, "size": fpath.stat().st_size, "sha256": sha256_file(fpath)}
                )

        # Sertakan skrip render lokal & auto-installer modul Python di dalam bundle agar mandiri
        for helper in ("render-local.ps1", "render-local.sh", "bootstrap-deps.py"):
            hpath = script_dir / helper
            if hpath.exists() and not (project_dir / helper).exists():
                zf.write(hpath, arcname=helper)
                files_manifest.append(
                    {"path": helper, "size": hpath.stat().st_size, "sha256": sha256_file(hpath)}
                )

        manifest = {
            "bundle_version": "1.0.0",
            "project_name": project_dir.name,
            "engine": engine,
            "source_host": platform.node() or "vps",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "requirements": ENGINE_REQS[engine],
            "render_steps": ENGINE_STEPS[engine],
            "output_expectation": {
                "output_dir": "." if engine == "html_canvas_offline" else "out",
                "output_kind": "html_preview" if engine == "html_canvas_offline" else "video_or_plate",
                "target_fps": args.fps,
                "resolution": args.resolution,
                "target_lufs": args.lufs,
            },
            "files": files_manifest,
        }
        manifest_bytes = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
        zf.writestr("render-bundle.json", manifest_bytes)

        sidecar_lines = [f"sha256:{sha256_bytes(manifest_bytes)}"]
        hmac_key = os.environ.get("ANIMASI_BUNDLE_HMAC_KEY", "").strip()
        if hmac_key:
            sidecar_lines.append(f"hmac-sha256:{compute_hmac(manifest_bytes, hmac_key)}")
        zf.writestr("render-bundle.sha256", ("\n".join(sidecar_lines) + "\n").encode("utf-8"))

    size_kb = out_zip.stat().st_size / 1024
    signed = "yes" if os.environ.get("ANIMASI_BUNDLE_HMAC_KEY", "").strip() else "sha256-only"
    print(f"[PACK_OK] engine={engine} files={len(files_manifest)} integrity={signed} size={size_kb:.1f}KB out={out_zip}")
    return 0


def unpack_bundle(args: argparse.Namespace) -> int:
    bundle = Path(args.unpack).resolve()
    if not bundle.is_file():
        raise SystemExit(f"File bundle tidak ditemukan: {bundle}")
    dest = Path(args.dest).resolve()
    dest.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(bundle, "r") as zf:
        zf.extractall(dest)

    ok_manifest, msg_manifest = verify_manifest_sidecar(dest)
    if not ok_manifest:
        print(f"[UNPACK_FAIL] {msg_manifest}")
        return 1

    manifest = json.loads((dest / "render-bundle.json").read_text(encoding="utf-8"))
    errors = []
    for entry in manifest.get("files", []):
        fp = dest / entry["path"]
        if not fp.is_file():
            errors.append(f"HILANG: {entry['path']}")
            continue
        actual = sha256_file(fp)
        if not hmac.compare_digest(actual, entry["sha256"]):
            errors.append(f"SHA256 BEDA: {entry['path']}")

    if errors:
        print("[UNPACK_FAIL]")
        for e in errors:
            print("  -", e)
        return 1

    print(
        f"[UNPACK_OK] project={manifest.get('project_name')} engine={manifest.get('engine')} "
        f"verified={len(manifest.get('files', []))} files+manifest dest={dest}"
    )
    print("Langkah render lokal:")
    print("  Windows   : .\\render-local.ps1")
    print("  Linux/Mac : bash ./render-local.sh")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="VPS <-> Lokal Render Bundle Packer")
    ap.add_argument("--project", help="Folder proyek yang akan dikemas")
    ap.add_argument("--engine", default="auto", help="Engine atau 'auto'")
    ap.add_argument("--out", default="render-bundle.zip", help="Path file zip output")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--resolution", default="1080x1920")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--include-videos", action="store_true", help="Sertakan MP4 di folder out/")
    ap.add_argument("--unpack", help="Ekstrak & verifikasi SHA-256 bundle .zip di komputer lokal")
    ap.add_argument("--dest", default="./render-project", help="Folder tujuan ekstrak")
    args = ap.parse_args()

    if args.unpack:
        return unpack_bundle(args)
    if args.project:
        return pack_project(args)
    ap.error("Isi --project <dir> untuk mengemas, atau --unpack <zip> untuk mengekstrak.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
