#!/usr/bin/env python3
"""Template render 3D headless Blender (bpy) untuk Animasi Studio.

Kompatibel dengan Blender 3.6, 4.x, dan 5.x (EEVEE_NEXT / EEVEE / CYCLES),
lengkap dengan fallback otomatis PNG sequence -> ffmpeg bila build Blender tidak
membawa FFmpeg internal.

Contoh pemakaian:
  blender --background --python render_shot_01.py -- \
    --spec media/blender_3d/blender_shot_spec.json \
    --shot shot_01 \
    --out media/blender_3d/renders/shot_01/plate.mp4
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import bpy
except ImportError as exc:  # pragma: no cover - dijalankan di dalam Blender
    raise SystemExit(
        "Script ini harus dijalankan di dalam Blender:\n"
        "  blender --background --python render_shot_01.py -- --spec spec.json --shot shot_01 --out plate.mp4"
    ) from exc


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    ap = argparse.ArgumentParser(description="Animasi Studio Blender bpy Renderer")
    ap.add_argument("--spec", default="", help="Path ke blender_shot_spec.json")
    ap.add_argument("--shot", default="shot_01", help="ID shot di dalam spec")
    ap.add_argument("--out", default="renders/shot_01/plate.mp4", help="Path output MP4/PNG")
    ap.add_argument("--frames-only", action="store_true", help="Render PNG sequence alih-alih MP4")
    ap.add_argument("--engine", default="", help="Override engine: BLENDER_EEVEE_NEXT | BLENDER_EEVEE | CYCLES")
    return ap.parse_args(argv)


def pick_engine(preferred: str = "") -> str:
    available = {item.identifier for item in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    candidates = [preferred] if preferred else []
    candidates += ["BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"]
    for c in candidates:
        if c and c in available:
            return c
    return next(iter(available))


def supports_ffmpeg_output() -> bool:
    try:
        items = {i.identifier for i in bpy.types.ImageFormatSettings.bl_rna.properties["file_format"].enum_items}
        return "FFMPEG" in items
    except Exception:
        return False


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def hex_to_rgba(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return (0.2, 0.65, 0.75, alpha)
    return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)) + (alpha,)


def make_material(name: str, hex_color: str, roughness: float = 0.35, metallic: float = 0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_rgba(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


def build_demo_stage(shot: dict) -> None:
    """Bangun panggung studio + objek hero prosedural. Ganti fungsi ini per proyek."""
    palette = shot.get("palette", {})
    bg_hex = palette.get("bg", "#0E1621")
    accent_hex = palette.get("accent", "#2DD4BF")
    force_hex = palette.get("force", "#FB7185")

    world = bpy.data.worlds.new("StudioWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = hex_to_rgba(bg_hex)
        bg.inputs[1].default_value = 0.8

    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    floor = bpy.context.active_object
    floor.data.materials.append(make_material("FloorMat", "#182433", roughness=0.65))

    bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0, 0, 1.0))
    hero = bpy.context.active_object
    hero.name = "HeroBlock"
    hero.data.materials.append(make_material("HeroMat", accent_hex, roughness=0.28, metallic=0.1))

    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.45, depth=2.6, location=(0, 0, 1.3))
    core = bpy.context.active_object
    core.name = "HeroCore"
    core.data.materials.append(make_material("CoreMat", force_hex, roughness=0.2, metallic=0.35))

    bpy.ops.object.light_add(type="AREA", location=(4.5, -4.5, 5.5))
    key = bpy.context.active_object
    key.data.energy = 320
    key.data.size = 3.5

    bpy.ops.object.light_add(type="AREA", location=(-4.0, 3.8, 3.5))
    rim = bpy.context.active_object
    rim.data.energy = 180
    rim.data.size = 2.5

    total_frames = int(shot.get("frame_end", 120))
    core.location.z = 1.3
    core.keyframe_insert(data_path="location", frame=1)
    core.location.z = 2.35
    core.keyframe_insert(data_path="location", frame=max(2, total_frames // 2))
    core.location.z = 1.3
    core.keyframe_insert(data_path="location", frame=max(3, total_frames))


def setup_camera_orbit(shot: dict) -> None:
    radius = float(shot.get("camera_radius", 6.5))
    height = float(shot.get("camera_height", 3.2))
    lens_mm = float(shot.get("lens_mm", 35.0))
    start_deg = float(shot.get("orbit_start_deg", -35.0))
    end_deg = float(shot.get("orbit_end_deg", 35.0))
    f_start = int(shot.get("frame_start", 1))
    f_end = int(shot.get("frame_end", 120))

    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 1.1))
    target = bpy.context.active_object
    target.name = "CameraTarget"

    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.data.lens = lens_mm
    bpy.context.scene.camera = cam

    track = cam.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    for f, deg in ((f_start, start_deg), (f_end, end_deg)):
        rad = math.radians(deg)
        cam.location = (radius * math.sin(rad), -radius * math.cos(rad), height)
        cam.keyframe_insert(data_path="location", frame=f)


def configure_sampling(scene, samples: int) -> None:
    """Set sample count secara aman di Blender 3.6, 4.x (EEVEE_NEXT), dan 5.x."""
    engine = scene.render.engine
    if engine == "CYCLES":
        scene.cycles.samples = samples
        if hasattr(scene.cycles, "use_denoising"):
            scene.cycles.use_denoising = True
        return
    if hasattr(scene, "eevee"):
        eevee = scene.eevee
        for attr in ("taa_render_samples", "render_samples"):
            if hasattr(eevee, attr):
                try:
                    setattr(eevee, attr, samples)
                    break
                except Exception:
                    pass


def configure_render(shot: dict, out_path: Path, engine_override: str, frames_only: bool) -> bool:
    """Return True bila memakai mode PNG sequence (baik diminta maupun fallback)."""
    scene = bpy.context.scene
    scene.render.engine = pick_engine(engine_override or shot.get("render_engine", ""))
    scene.render.resolution_x = int(shot.get("width", 1080))
    scene.render.resolution_y = int(shot.get("height", 1920))
    scene.render.resolution_percentage = 100
    scene.render.fps = int(shot.get("fps", 30))
    scene.frame_start = int(shot.get("frame_start", 1))
    scene.frame_end = int(shot.get("frame_end", 120))

    configure_sampling(scene, int(shot.get("samples", 24)))
    out_path.parent.mkdir(parents=True, exist_ok=True)

    use_png_seq = frames_only or not supports_ffmpeg_output()
    if use_png_seq:
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = str(out_path.parent / "frame_")
        return True

    scene.render.image_settings.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "HIGH"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    scene.render.filepath = str(out_path)
    return False


def mux_png_to_mp4(frames_dir: Path, out_mp4: Path, fps: int, frame_start: int) -> bool:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print(f"[BLENDER_PNG_SAVED] ffmpeg tidak ditemukan di PATH; frame PNG tersimpan di {frames_dir}")
        return False
    pattern = str(frames_dir / "frame_%04d.png")
    cmd = [
        ffmpeg,
        "-y",
        "-framerate",
        str(fps),
        "-start_number",
        str(frame_start),
        "-i",
        pattern,
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "18",
        str(out_mp4),
    ]
    res = subprocess.run(cmd)
    if res.returncode != 0:
        print(f"[BLENDER_MUX_WARN] ffmpeg gagal (exit {res.returncode}); frame PNG tetap tersimpan di {frames_dir}")
        return False
    return True


def main() -> None:
    args = parse_args()
    shot: dict = {
        "id": args.shot,
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "frame_start": 1,
        "frame_end": 120,
        "samples": 24,
    }
    if args.spec:
        spec_path = Path(args.spec)
        if spec_path.exists():
            data = json.loads(spec_path.read_text(encoding="utf-8"))
            for item in data.get("shots", []):
                if item.get("id") == args.shot:
                    shot.update(item)
                    break

    clear_scene()
    build_demo_stage(shot)
    setup_camera_orbit(shot)
    out_path = Path(args.out).resolve()
    used_png = configure_render(shot, out_path, args.engine, args.frames_only)
    bpy.ops.render.render(animation=True)

    if used_png and not args.frames_only and out_path.suffix.lower() == ".mp4":
        mux_png_to_mp4(out_path.parent, out_path, int(shot.get("fps", 30)), int(shot.get("frame_start", 1)))

    print(
        f"[BLENDER_RENDER_OK] shot={shot.get('id')} engine={bpy.context.scene.render.engine} "
        f"png_fallback={used_png} out={out_path}"
    )


if __name__ == "__main__":
    main()
