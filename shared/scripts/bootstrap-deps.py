#!/usr/bin/env python3
"""Cek & pasang otomatis modul Python yang dibutuhkan Animasi Studio jika belum terpasang.

Contoh:
  python bootstrap-deps.py                # cek & pasang modul yang kurang (Free+Pro)
  python bootstrap-deps.py --tier free    # hanya modul inti Edisi Free (pillow, numpy, scipy)
  python bootstrap-deps.py --check-only   # cek saja tanpa memasang
"""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys

# (nama_modul_import, nama_paket_pip, wajib_untuk_tier)
DEPS: list[tuple[str, str, set[str]]] = [
    ("PIL", "pillow", {"free", "pro", "both"}),
    ("numpy", "numpy", {"free", "pro", "both"}),
    ("scipy", "scipy", {"free", "pro", "both"}),
    ("faster_whisper", "faster-whisper", {"pro", "both"}),
]


def is_installed(import_name: str) -> bool:
    return importlib.util.find_spec(import_name) is not None


def install_packages(packages: list[str], use_user: bool = False) -> tuple[bool, str]:
    cmd = [sys.executable, "-m", "pip", "install"]
    if use_user:
        cmd.append("--user")
    cmd.extend(packages)
    print(f"[BOOTSTRAP] Menjalankan: {' '.join(cmd)}")
    res = subprocess.run(cmd, text=True)
    return res.returncode == 0, " ".join(cmd)


def main() -> int:
    ap = argparse.ArgumentParser(description="Auto-installer dependensi Python Animasi Studio")
    ap.add_argument("--tier", default="both", choices=["free", "pro", "both"], help="Paket modul berdasarkan tier")
    ap.add_argument("--check-only", action="store_true", help="Hanya cek status, jangan install")
    ap.add_argument("--user", action="store_true", help="Pasang dengan flag --user")
    ap.add_argument("--include-whisper", action="store_true", help="Selalu sertakan faster-whisper meski tier=free")
    args = ap.parse_args()

    wanted: list[tuple[str, str]] = []
    for mod, pkg, tiers in DEPS:
        if args.tier in tiers or (args.include_whisper and mod == "faster_whisper"):
            wanted.append((mod, pkg))

    missing: list[tuple[str, str]] = []
    for mod, pkg in wanted:
        ok = is_installed(mod)
        print(f"  - {mod:<16} ({pkg:<14}): {'OK' if ok else 'BELUM ADA'}")
        if not ok:
            missing.append((mod, pkg))

    if not missing:
        print("[BOOTSTRAP_OK] Semua modul Python yang dibutuhkan sudah terpasang.")
        return 0

    if args.check_only:
        print(f"[BOOTSTRAP_MISSING] Perlu dipasang: {', '.join(pkg for _, pkg in missing)}")
        return 1

    pkgs = [pkg for _, pkg in missing]
    # Coba install sekaligus terlebih dahulu (lebih cepat)
    ok, _ = install_packages(pkgs, use_user=args.user)
    if not ok:
        print("[BOOTSTRAP] Instalasi sekaligus gagal; mencoba satu per satu agar modul lain tetap terpasang...")
        failed: list[str] = []
        for mod, pkg in missing:
            if is_installed(mod):
                continue
            single_ok, _ = install_packages([pkg], use_user=args.user)
            if not single_ok and not args.user:
                print(f"[BOOTSTRAP] Mencoba ulang {pkg} dengan --user ...")
                single_ok, _ = install_packages([pkg], use_user=True)
            if not single_ok:
                failed.append(pkg)
        if failed:
            print(f"[BOOTSTRAP_PARTIAL] Gagal memasang: {', '.join(failed)}")
            print("Catatan: beberapa paket (mis. faster-whisper) mungkin belum punya wheel untuk versi Python Anda.")
            return 2

    # Verifikasi ulang setelah instalasi
    still_missing = [pkg for mod, pkg in missing if not is_installed(mod)]
    if still_missing:
        print(f"[BOOTSTRAP_PARTIAL] Masih belum terdeteksi: {', '.join(still_missing)}")
        return 2

    print("[BOOTSTRAP_OK] Semua modul Python berhasil dipasang dan terverifikasi.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
