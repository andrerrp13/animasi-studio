#!/usr/bin/env python3
"""Cek lingkungan lintas OS untuk Animasi Studio (Free & Pro)."""
from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def run_ver(cmd: list[str]) -> str | None:
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        out = (res.stdout or res.stderr).strip().splitlines()
        return out[0][:120] if out else None
    except Exception:
        return None


def probe_tool(name: str, args: list[str]) -> dict:
    path = shutil.which(name)
    if not path:
        return {"installed": False, "path": None, "version": None}
    return {"installed": True, "path": path, "version": run_ver([path, *args])}


def probe_py_module(mod: str) -> bool:
    return importlib.util.find_spec(mod) is not None


def probe_blender() -> dict:
    info = probe_tool("blender", ["--version"])
    if info["installed"]:
        return info
    if platform.system() == "Windows":
        base = Path("C:/Program Files/Blender Foundation")
        if base.exists():
            exes = sorted(base.glob("Blender*/blender.exe"), reverse=True)
            if exes:
                return {"installed": True, "path": str(exes[0]), "version": run_ver([str(exes[0]), "--version"])}
    return info


def main() -> int:
    ap = argparse.ArgumentParser(description="Cek kesiapan alat render lokal/VPS")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    args = ap.parse_args()

    py_mods = {m: probe_py_module(m) for m in ("PIL", "numpy", "scipy", "faster_whisper")}
    report = {
        "os": platform.platform(),
        "python": {"version": sys.version.split()[0], "executable": sys.executable},
        "tools": {
            "node": probe_tool("node", ["-v"]),
            "npm": probe_tool("npm", ["-v"]),
            "ffmpeg": probe_tool("ffmpeg", ["-version"]),
            "ffprobe": probe_tool("ffprobe", ["-version"]),
            "blender": probe_blender(),
            "nvidia_smi": probe_tool("nvidia-smi", ["--query-gpu=name", "--format=csv,noheader"]),
        },
        "python_modules": py_mods,
    }

    can_free_2d = report["tools"]["ffmpeg"]["installed"] and py_mods["PIL"] and py_mods["numpy"]
    can_remotion = report["tools"]["node"]["installed"] and report["tools"]["ffmpeg"]["installed"]
    can_blender = report["tools"]["blender"]["installed"]
    can_sync = py_mods["faster_whisper"]

    report["readiness"] = {
        "free_2d_pillow": can_free_2d,
        "html_canvas_offline": True,
        "remotion_2d_3d": can_remotion,
        "blender_3d": can_blender,
        "whisper_word_sync": can_sync,
        "gpu_detected": report["tools"]["nvidia_smi"]["installed"],
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    print("=== CEK LINGKUNGAN ANIMASI STUDIO ===")
    print(f"OS     : {report['os']}")
    print(f"Python : {report['python']['version']} ({report['python']['executable']})")
    print("\n[Alat Sistem]")
    for k, v in report["tools"].items():
        status = "OK" if v["installed"] else "TIDAK ADA"
        ver = f" ({v['version']})" if v["version"] else ""
        print(f"  - {k:<12}: {status}{ver}")
    print("\n[Modul Python]")
    for m, ok in py_mods.items():
        print(f"  - {m:<16}: {'OK' if ok else 'BELUM TERPASANG'}")
    print("\n[Kesiapan Mode]")
    for k, ok in report["readiness"].items():
        print(f"  - {k:<22}: {'SIAP' if ok else 'BELUM'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
