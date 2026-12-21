#!/usr/bin/env python3
"""Cek & pasang otomatis prasyarat Animasi Studio (modul Python + opsional software sistem).

Dirancang untuk:
- Agen lokal berterminal (Antigravity, Claude Code, OpenCode CLI/Desktop, Codex, Gemini CLI)
- VPS Linux (mode --vps-mode untuk hemat RAM/disk bila hanya menulis kode)
- Web chat AI (mode --print-guide untuk menampilkan panduan instalasi siap salin)

Contoh:
  python bootstrap-deps.py --tier both                  # cek & pasang modul Python yang kurang
  python bootstrap-deps.py --tier both --install-system # cek & pasang juga Node/FFmpeg/Blender bila kurang
  python bootstrap-deps.py --vps-mode --check-only      # cek ringan khusus VPS (kode saja)
  python bootstrap-deps.py --print-guide                # cetak panduan instalasi lintas OS
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import platform
import shutil
import subprocess
import sys

# (nama_modul_import, nama_paket_pip, wajib_untuk_tier)
PY_DEPS: list[tuple[str, str, set[str]]] = [
    ("PIL", "pillow", {"free", "pro", "both"}),
    ("numpy", "numpy", {"free", "pro", "both"}),
    ("scipy", "scipy", {"free", "pro", "both"}),
    ("faster_whisper", "faster-whisper", {"pro", "both"}),
]

# Software sistem lintas OS: winget (Windows), apt (Debian/Ubuntu), brew (macOS)
SYSTEM_PKGS = {
    "node": {
        "check": ["node"],
        "label": "Node.js (LTS)",
        "windows": ["winget", "install", "-e", "--id", "OpenJS.NodeJS.LTS", "--accept-package-agreements", "--accept-source-agreements"],
        "linux": ["apt-get", "install", "-y", "nodejs", "npm"],
        "darwin": ["brew", "install", "node"],
        "needed_for": "pro/remotion/playwright",
    },
    "ffmpeg": {
        "check": ["ffmpeg", "ffprobe"],
        "label": "FFmpeg & FFprobe",
        "windows": ["winget", "install", "-e", "--id", "Gyan.FFmpeg", "--accept-package-agreements", "--accept-source-agreements"],
        "linux": ["apt-get", "install", "-y", "ffmpeg"],
        "darwin": ["brew", "install", "ffmpeg"],
        "needed_for": "free+pro video & audio",
    },
    "blender": {
        "check": ["blender"],
        "label": "Blender 3D",
        "windows": ["winget", "install", "-e", "--id", "BlenderFoundation.Blender", "--accept-package-agreements", "--accept-source-agreements"],
        "linux": ["apt-get", "install", "-y", "blender"],
        "darwin": ["brew", "install", "--cask", "blender"],
        "needed_for": "opsional 3D Blender",
    },
}


def is_installed(import_name: str) -> bool:
    return importlib.util.find_spec(import_name) is not None


def has_system_tool(name: str) -> bool:
    spec = SYSTEM_PKGS[name]
    if all(shutil.which(cmd) for cmd in spec["check"]):
        return True
    if name == "blender" and platform.system() == "Windows":
        from pathlib import Path

        base = Path("C:/Program Files/Blender Foundation")
        if base.exists() and list(base.glob("Blender*/blender.exe")):
            return True
    return False


def detect_os_key() -> str:
    sys_name = platform.system().lower()
    if "windows" in sys_name:
        return "windows"
    if "darwin" in sys_name:
        return "darwin"
    return "linux"


def format_install_cmd(tool: str, os_key: str) -> str:
    cmd = SYSTEM_PKGS[tool][os_key]
    if os_key == "linux":
        return "sudo apt-get update && sudo " + " ".join(cmd)
    return " ".join(cmd)


def print_guide() -> None:
    print("=== PANDUAN INSTALASI PRASYARAT ANIMASI STUDIO ===")
    print("\n1) Windows (PowerShell — Antigravity / Claude Code / OpenCode Desktop):")
    print("   winget install -e --id Python.Python.3.13")
    print("   winget install -e --id OpenJS.NodeJS.LTS")
    print("   winget install -e --id Gyan.FFmpeg")
    print("   winget install -e --id BlenderFoundation.Blender   # opsional bila pakai 3D Blender")
    print("   python -m pip install pillow numpy scipy faster-whisper")
    print("\n2) Linux / VPS Ubuntu/Debian (SSH / OpenCode CLI / Claude Code):")
    print("   sudo apt-get update && sudo apt-get install -y python3 python3-pip ffmpeg nodejs npm")
    print("   # Opsional bila render Blender langsung di mesin ini:")
    print("   sudo apt-get install -y blender")
    print("   # Opsional bila VPS hanya menulis kode (kirim .zip ke lokal):")
    print("   python3 shared/scripts/bootstrap-deps.py --vps-mode --check-only")
    print("   # Bila render 2D/alignment di VPS:")
    print("   python3 -m pip install pillow numpy scipy faster-whisper")
    print("\n3) macOS (Homebrew):")
    print("   brew install python node ffmpeg")
    print("   brew install --cask blender   # opsional bila pakai 3D Blender")
    print("   python3 -m pip install pillow numpy scipy faster-whisper")


def install_py_packages(packages: list[str], use_user: bool = False) -> bool:
    cmd = [sys.executable, "-m", "pip", "install"]
    if use_user:
        cmd.append("--user")
    cmd.extend(packages)
    print(f"[BOOTSTRAP] Menjalankan: {' '.join(cmd)}")
    res = subprocess.run(cmd, text=True)
    return res.returncode == 0


def install_system_tools(missing_tools: list[str]) -> list[str]:
    os_key = detect_os_key()
    failed: list[str] = []

    if os_key == "windows" and not shutil.which("winget"):
        print("[BOOTSTRAP_SYS] winget tidak ditemukan. Jalankan panduan manual di bawah:")
        for t in missing_tools:
            print(f"  - {SYSTEM_PKGS[t]['label']}: {format_install_cmd(t, os_key)}")
        return missing_tools

    if os_key == "darwin" and not shutil.which("brew"):
        print("[BOOTSTRAP_SYS] Homebrew (brew) tidak ditemukan. Pasang Homebrew dulu atau install manual:")
        for t in missing_tools:
            print(f"  - {SYSTEM_PKGS[t]['label']}: {format_install_cmd(t, os_key)}")
        return missing_tools

    if os_key == "linux":
        if not shutil.which("apt-get"):
            print("[BOOTSTRAP_SYS] apt-get tidak ditemukan (distro non-Debian). Pasang manual:")
            for t in missing_tools:
                print(f"  - {SYSTEM_PKGS[t]['label']}: pasang '{t}' lewat package manager distro Anda.")
            return missing_tools
        is_root = hasattr(os, "geteuid") and os.geteuid() == 0
        can_sudo_nopass = False
        if not is_root and shutil.which("sudo"):
            chk = subprocess.run(["sudo", "-n", "true"], capture_output=True)
            can_sudo_nopass = chk.returncode == 0
        if not is_root and not can_sudo_nopass:
            print("[BOOTSTRAP_SYS] Perlu hak sudo/root di Linux. Jalankan perintah berikut secara manual:")
            for t in missing_tools:
                print(f"  {format_install_cmd(t, os_key)}")
            return missing_tools
        prefix = [] if is_root else ["sudo", "-n"]
        subprocess.run([*prefix, "apt-get", "update"], check=False)
        for t in missing_tools:
            cmd = [*prefix, *SYSTEM_PKGS[t]["linux"]]
            print(f"[BOOTSTRAP_SYS] Menjalankan: {' '.join(cmd)}")
            res = subprocess.run(cmd)
            if res.returncode != 0:
                failed.append(t)
            elif not has_system_tool(t):
                print(f"[BOOTSTRAP_SYS_INFO] {SYSTEM_PKGS[t]['label']} terpasang (exit 0); buka terminal baru bila belum terbaca di PATH.")
        return failed

    for t in missing_tools:
        cmd = SYSTEM_PKGS[t][os_key]
        print(f"[BOOTSTRAP_SYS] Menjalankan: {' '.join(cmd)}")
        res = subprocess.run(cmd)
        if res.returncode != 0:
            failed.append(t)
        elif not has_system_tool(t):
            print(f"[BOOTSTRAP_SYS_INFO] {SYSTEM_PKGS[t]['label']} terpasang (exit 0); buka terminal baru agar PATH terbarui.")
    return failed


def main() -> int:
    ap = argparse.ArgumentParser(description="Auto-installer prasyarat Python & sistem Animasi Studio")
    ap.add_argument("--tier", default="both", choices=["free", "pro", "both"])
    ap.add_argument("--check-only", action="store_true", help="Hanya cek status, jangan install")
    ap.add_argument("--user", action="store_true", help="Pasang paket pip dengan flag --user")
    ap.add_argument("--include-whisper", action="store_true", help="Selalu sertakan faster-whisper meski tier=free")
    ap.add_argument("--install-system", action="store_true", help="Pasang software sistem yang kurang (FFmpeg untuk Free; FFmpeg/Node/Blender untuk Pro/both; Blender opt-in via --include-blender di Free)")
    ap.add_argument("--include-blender", action="store_true", help="Sertakan Blender saat cek/install sistem (opsional secara default pada --vps-mode)")
    ap.add_argument("--vps-mode", action="store_true", help="Profil ringan VPS code-only (hanya cek Python, tanpa faster-whisper/Blender)")
    ap.add_argument("--print-guide", action="store_true", help="Cetak panduan instalasi lintas OS (cocok untuk web chat AI)")
    args = ap.parse_args()

    if args.print_guide:
        print_guide()
        return 0

    os_key = detect_os_key()
    wanted_py: list[tuple[str, str]] = []
    if args.vps_mode:
        print("[MODE] VPS code-only: hanya cek kesiapan dasar (skip faster-whisper & Blender).")
    else:
        for mod, pkg, tiers in PY_DEPS:
            if args.tier in tiers or (args.include_whisper and mod == "faster_whisper"):
                wanted_py.append((mod, pkg))

    print("[1/2] Modul Python:")
    missing_py: list[tuple[str, str]] = []
    if not wanted_py:
        print("  - (dilewati pada --vps-mode)")
    for mod, pkg in wanted_py:
        ok = is_installed(mod)
        print(f"  - {mod:<16} ({pkg:<14}): {'OK' if ok else 'BELUM ADA'}")
        if not ok:
            missing_py.append((mod, pkg))

    # Cek software sistem
    wanted_sys: list[str] = []
    if not args.vps_mode:
        wanted_sys.append("ffmpeg")
        if args.tier in {"pro", "both"}:
            wanted_sys.append("node")
        if args.include_blender or (args.install_system and args.tier in {"pro", "both"}):
            wanted_sys.append("blender")
    elif args.include_blender:
        wanted_sys.append("blender")

    print("\n[2/2] Software Sistem:")
    missing_sys: list[str] = []
    if not wanted_sys:
        print("  - (dilewati pada --vps-mode)")
    for tool in wanted_sys:
        ok = has_system_tool(tool)
        print(f"  - {SYSTEM_PKGS[tool]['label']:<20}: {'OK' if ok else 'BELUM ADA'}")
        if not ok:
            missing_sys.append(tool)

    if not missing_py and not missing_sys:
        print("\n[BOOTSTRAP_OK] Semua prasyarat yang dibutuhkan sudah terpasang.")
        return 0

    if args.check_only:
        if missing_py:
            print(f"\n[BOOTSTRAP_MISSING_PY] {', '.join(pkg for _, pkg in missing_py)}")
        if missing_sys:
            print(f"[BOOTSTRAP_MISSING_SYS] {', '.join(missing_sys)}")
            for t in missing_sys:
                print(f"  Perintah ({os_key}): {format_install_cmd(t, os_key)}")
        return 1

    py_failed: list[str] = []
    if missing_py:
        pkgs = [pkg for _, pkg in missing_py]
        if not install_py_packages(pkgs, use_user=args.user):
            print("[BOOTSTRAP] Instalasi sekaligus gagal; mencoba satu per satu...")
            for mod, pkg in missing_py:
                if is_installed(mod):
                    continue
                ok_single = install_py_packages([pkg], use_user=args.user)
                if not ok_single and not args.user:
                    ok_single = install_py_packages([pkg], use_user=True)
                if not ok_single:
                    py_failed.append(pkg)
        # Verifikasi ulang pasca-install agar tidak ada laporan palsu OK
        for mod, pkg in missing_py:
            if not is_installed(mod) and pkg not in py_failed:
                print(f"[BOOTSTRAP_VERIFY_FAIL] Modul '{pkg}' tidak terdeteksi di interpreter: {sys.executable}")
                py_failed.append(pkg)

    sys_failed: list[str] = []
    if missing_sys:
        if args.install_system:
            sys_failed = install_system_tools(missing_sys)
        else:
            print("\n[INFO] Software sistem berikut belum terpasang (jalankan dengan --install-system atau install manual):")
            for t in missing_sys:
                print(f"  - {SYSTEM_PKGS[t]['label']}: {format_install_cmd(t, os_key)}")

    if py_failed or sys_failed:
        if py_failed:
            print(f"[BOOTSTRAP_PARTIAL_PY] Gagal: {', '.join(py_failed)}")
        if sys_failed:
            print(f"[BOOTSTRAP_PARTIAL_SYS] Belum otomatis terpasang: {', '.join(sys_failed)}")
        return 2

    if missing_sys and not args.install_system:
        print("[BOOTSTRAP_OK_PY] Modul Python siap; software sistem opsional/belum terpasang.")
        return 0

    print("\n[BOOTSTRAP_OK] Semua prasyarat berhasil dipasang dan terverifikasi.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
