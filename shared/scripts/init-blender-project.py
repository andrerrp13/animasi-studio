#!/usr/bin/env python3
"""Scaffold proyek 3D Blender lengkap untuk Animasi Studio (Free & Pro).

Membuat struktur portabel siap render lokal maupun dikemas dari VPS:
  <dest>/
    media/blender_3d/
      manifest.json
      blender_shot_spec.json
      shots/render_shot_01.py      (salinan dari shared/templates/blender_scene_template.py)
      renders/
      remotion_overlays/

Contoh:
  python init-blender-project.py --dest ./proyek-3d --shot shot_01 --width 1080 --height 1920 --fps 30 --frames 90
"""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATE_PY = SCRIPT_DIR.parent / "templates" / "blender_scene_template.py"


def init_blender_project(
    dest: Path,
    shot_id: str = "shot_01",
    width: int = 1080,
    height: int = 1920,
    fps: int = 30,
    frames: int = 120,
    samples: int = 24,
    pipeline: str = "blender_bpy",
) -> Path:
    base = dest / "media" / "blender_3d"
    shots_dir = base / "shots"
    renders_dir = base / "renders" / shot_id
    overlays_dir = base / "remotion_overlays"
    for d in (shots_dir, renders_dir, overlays_dir):
        d.mkdir(parents=True, exist_ok=True)

    target_script = shots_dir / f"render_{shot_id}.py"
    if not TEMPLATE_PY.is_file():
        raise FileNotFoundError(f"Template Blender tidak ditemukan: {TEMPLATE_PY}")
    shutil.copy2(TEMPLATE_PY, target_script)

    shot_entry = {
        "id": shot_id,
        "width": width,
        "height": height,
        "fps": fps,
        "frame_start": 1,
        "frame_end": frames,
        "samples": samples,
        "lens_mm": 35.0,
        "camera_radius": 6.5,
        "camera_height": 3.2,
        "orbit_start_deg": -35.0,
        "orbit_end_deg": 35.0,
        "palette": {
            "bg": "#0E1621",
            "accent": "#2DD4BF",
            "force": "#FB7185",
        },
        "script": f"media/blender_3d/shots/render_{shot_id}.py",
        "output_plate": f"media/blender_3d/renders/{shot_id}/plate.mp4",
    }

    spec = {
        "schema_version": "1.0.0",
        "project_name": dest.name,
        "pipeline": pipeline,
        "shots": [shot_entry],
    }
    (base / "blender_shot_spec.json").write_text(
        json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    manifest = {
        "pipeline": pipeline,
        "project_name": dest.name,
        "shots": [
            {
                "id": shot_id,
                "script": shot_entry["script"],
                "plate": shot_entry["output_plate"],
                "fps": fps,
                "resolution": f"{width}x{height}",
                "status": "pending_render",
            }
        ],
    }
    (base / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return base


def main() -> int:
    ap = argparse.ArgumentParser(description="Scaffold proyek 3D Blender Animasi Studio")
    ap.add_argument("--dest", required=True, help="Folder proyek tujuan")
    ap.add_argument("--shot", default="shot_01", help="ID shot pertama")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--frames", type=int, default=120)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--pipeline", default="blender_bpy", choices=["blender_bpy", "hybrid_blender_remotion"])
    args = ap.parse_args()

    out = init_blender_project(
        Path(args.dest),
        shot_id=args.shot,
        width=args.width,
        height=args.height,
        fps=args.fps,
        frames=args.frames,
        samples=args.samples,
        pipeline=args.pipeline,
    )
    print(f"[BLENDER_INIT_OK] {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
