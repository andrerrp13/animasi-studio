#!/usr/bin/env python3
"""Validator menyeluruh suite plugin Animasi Studio (portabilitas, keamanan, integritas, round-trip)."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"AIza[0-9A-Za-z_-]{20,}"),
    re.compile(r"sk-ant-[A-Za-z0-9_-]{20,}"),
]
ABS_PATH_PATTERNS = [
    re.compile(r"[A-Za-z]:\\Users\\", re.IGNORECASE),
    re.compile(r"E:\\belajar-agent", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z0-9_])/home/[A-Za-z0-9_-]+/"),
    re.compile(r"(?<![A-Za-z0-9_])/Users/[A-Za-z0-9_-]+/"),
]
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")
IGNORE_FILES_ABS = {"REVIEW-CLAUDE-SYNCERA.md", "REVIEW-CLAUDE-SYNCERA-V2.md"}


def check_json(path: Path, errors: list[str]) -> dict | None:
    if not path.is_file():
        errors.append(f"JSON hilang: {path.relative_to(ROOT)}")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"JSON tidak valid ({path.relative_to(ROOT)}): {exc}")
        return None


def check_skill_frontmatter(path: Path, expected_name: str, errors: list[str]) -> None:
    if not path.is_file():
        errors.append(f"SKILL.md hilang: {path.relative_to(ROOT)}")
        return
    txt = path.read_text(encoding="utf-8")
    if not txt.startswith("---\n"):
        errors.append(f"Frontmatter YAML hilang di {path.relative_to(ROOT)}")
        return
    end = txt.find("\n---", 4)
    if end == -1:
        errors.append(f"Penutup frontmatter YAML hilang di {path.relative_to(ROOT)}")
        return
    fm = txt[4:end]
    if f"name: {expected_name}" not in fm:
        errors.append(f"Frontmatter name mismatch di {path.relative_to(ROOT)} (harus {expected_name})")
    if "description:" not in fm:
        errors.append(f"Frontmatter description hilang di {path.relative_to(ROOT)}")


def check_no_secrets_and_abs_paths(errors: list[str]) -> None:
    for p in ROOT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in {".md", ".json", ".py", ".ps1", ".sh"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        rel = p.relative_to(ROOT)
        for pat in SECRET_PATTERNS:
            if pat.search(txt):
                errors.append(f"POTENSI SECRET TERDETEKSI di {rel}")
        if p.name in IGNORE_FILES_ABS or p.name == "validate-plugin.py":
            continue
        for pat in ABS_PATH_PATTERNS:
            if pat.search(txt):
                errors.append(f"PATH ABSOLUT DITEMUKAN di {rel} (pola: {pat.pattern})")


def check_no_pycache(errors: list[str]) -> None:
    for p in ROOT.rglob("*"):
        if p.name == "__pycache__" or p.suffix.lower() == ".pyc":
            errors.append(f"Cache Python tertinggal di repo plugin: {p.relative_to(ROOT)}")


def check_markdown_links(errors: list[str]) -> None:
    for sub in ("animasi-studio-free", "animasi-studio-pro"):
        for md in (ROOT / sub).rglob("*.md"):
            txt = md.read_text(encoding="utf-8")
            for m in MD_LINK_RE.finditer(txt):
                target = m.group(1).strip()
                if not target or target.startswith(("http://", "https://", "mailto:", "file://")):
                    continue
                resolved = (md.parent / target).resolve()
                if not resolved.exists():
                    errors.append(f"BROKEN LINK di {md.relative_to(ROOT)} -> {target}")


def check_roundtrip_and_tamper(errors: list[str]) -> None:
    init_py = ROOT / "shared" / "scripts" / "init-blender-project.py"
    pack_py = ROOT / "shared" / "scripts" / "pack-for-local.py"
    with tempfile.TemporaryDirectory(prefix="animasi_val_") as td:
        tmp = Path(td)
        proj = tmp / "blender_demo"
        zip_path = tmp / "bundle.zip"
        unpacked = tmp / "unpacked"
        tampered_zip = tmp / "tampered.zip"
        tampered_out = tmp / "tampered_out"

        r1 = subprocess.run([sys.executable, str(init_py), "--dest", str(proj), "--frames", "30"], capture_output=True, text=True)
        if r1.returncode != 0:
            errors.append(f"init-blender-project.py gagal: {r1.stderr or r1.stdout}")
            return
        r2 = subprocess.run([sys.executable, str(pack_py), "--project", str(proj), "--engine", "auto", "--out", str(zip_path)], capture_output=True, text=True)
        if r2.returncode != 0 or "[PACK_OK] engine=blender_bpy" not in r2.stdout:
            errors.append(f"pack-for-local.py pack gagal: {r2.stdout} {r2.stderr}")
            return
        r3 = subprocess.run([sys.executable, str(pack_py), "--unpack", str(zip_path), "--dest", str(unpacked)], capture_output=True, text=True)
        if r3.returncode != 0 or "[UNPACK_OK]" not in r3.stdout:
            errors.append(f"pack-for-local.py unpack gagal: {r3.stdout} {r3.stderr}")
            return

        # Negative test: ubah 1 byte di render-bundle.json -> harus GAGAL saat unpack!
        with zipfile.ZipFile(zip_path, "r") as zin, zipfile.ZipFile(tampered_zip, "w") as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "render-bundle.json":
                    data = data.replace(b'"blender_bpy"', b'"python_pillow"')
                zout.writestr(item, data)
        r4 = subprocess.run([sys.executable, str(pack_py), "--unpack", str(tampered_zip), "--dest", str(tampered_out)], capture_output=True, text=True)
        if r4.returncode == 0:
            errors.append("SECURITY FAIL: pack-for-local.py --unpack menerima render-bundle.json yang telah dimodifikasi!")


def check_runner_dryrun(errors: list[str]) -> None:
    runner = ROOT / "adapters-sdk" / "run_animasi_agent.py"
    for prov, tier, mode in (
        ("claude", "pro", "teknika-3d"),
        ("gemini", "free", "motion-explainer"),
        ("gpt", "pro", "robmotion-3d"),
        ("deepseek", "free", "blender-3d"),
    ):
        res = subprocess.run(
            [sys.executable, str(runner), "--provider", prov, "--tier", tier, "--mode", mode, "--brief", "Uji validasi", "--dry-run"],
            capture_output=True,
            text=True,
        )
        if res.returncode != 0:
            errors.append(f"run_animasi_agent.py --dry-run gagal ({prov}/{tier}): {res.stderr or res.stdout}")


def main() -> int:
    errors: list[str] = []

    required_files = [
        "README.md",
        "MATRIX-SUMBER-FITUR.md",
        "CREDITS.md",
        "NOTICE",
        "LICENSE",
        ".gitignore",
        "install.ps1",
        "install.sh",
        "shared/references/katalog-gaya-terpadu.md",
        "shared/references/blender-3d-guide.md",
        "shared/references/vps-to-local-render.md",
        "shared/references/audio-dan-sync.md",
        "shared/references/qa-dan-etika.md",
        "shared/references/instalasi-prasyarat.md",
        "shared/templates/blender_scene_template.py",
        "shared/scripts/check-env.py",
        "shared/scripts/bootstrap-deps.py",
        "shared/scripts/init-blender-project.py",
        "shared/scripts/pack-for-local.py",
        "shared/scripts/render-local.ps1",
        "shared/scripts/render-local.sh",
        "animasi-studio-free/PROMPT-PORTABEL.md",
        "animasi-studio-free/adapters/claude-free.md",
        "animasi-studio-free/adapters/gemini-free.md",
        "animasi-studio-free/adapters/gpt-free.md",
        "animasi-studio-free/adapters/deepseek-free.md",
        "animasi-studio-pro/adapters/claude-pro.md",
        "animasi-studio-pro/adapters/gemini-pro.md",
        "animasi-studio-pro/adapters/gpt-pro.md",
        "animasi-studio-pro/adapters/deepseek-pro.md",
        "animasi-studio-pro/commands/animasi.md",
        "animasi-studio-pro/commands/animasi-3d.md",
        "animasi-studio-pro/commands/animasi-vps.md",
        "adapters-sdk/run_animasi_agent.py",
        "adapters-sdk/README.md",
    ]
    for rel in required_files:
        if not (ROOT / rel).is_file():
            errors.append(f"File wajib hilang: {rel}")

    if (ROOT / "animasi-studio-pro/.claude-plugin/marketplace.json").exists():
        errors.append("Duplikat marketplace.json masih ada di animasi-studio-pro/.claude-plugin/")

    json_files = [
        ".claude-plugin/marketplace.json",
        "shared/schema/project.schema.json",
        "shared/schema/render-bundle.schema.json",
        "animasi-studio-free/.claude-plugin/plugin.json",
        "animasi-studio-free/.codex-plugin/plugin.json",
        "animasi-studio-free/plugin.manifest.json",
        "animasi-studio-pro/.claude-plugin/plugin.json",
        "animasi-studio-pro/.codex-plugin/plugin.json",
        "animasi-studio-pro/.grok-plugin/marketplace.json",
        "animasi-studio-pro/.agents/plugins/marketplace.json",
        "animasi-studio-pro/plugin.manifest.json",
        "adapters-sdk/providers.json",
    ]
    for rel in json_files:
        check_json(ROOT / rel, errors)

    check_skill_frontmatter(ROOT / "animasi-studio-free/SKILL.md", "animasi-studio-free", errors)
    check_skill_frontmatter(ROOT / "animasi-studio-pro/SKILL.md", "animasi-studio-pro", errors)

    free_m = check_json(ROOT / "animasi-studio-free/plugin.manifest.json", errors)
    pro_m = check_json(ROOT / "animasi-studio-pro/plugin.manifest.json", errors)
    pro_pj = check_json(ROOT / "animasi-studio-pro/.claude-plugin/plugin.json", errors)
    if free_m and free_m.get("tier") != "free":
        errors.append("animasi-studio-free/plugin.manifest.json tier harus 'free'")
    if pro_m and pro_m.get("tier") != "pro":
        errors.append("animasi-studio-pro/plugin.manifest.json tier harus 'pro'")
    if pro_m and pro_pj and pro_m.get("commands") != pro_pj.get("commands"):
        errors.append("commands di animasi-studio-pro/.claude-plugin/plugin.json tidak cocok dengan plugin.manifest.json")
    if pro_m and "vps_direct" in pro_m.get("render_targets", []):
        errors.append("vps_direct belum terimplementasi dan harus dihapus dari render_targets")

    check_no_secrets_and_abs_paths(errors)
    check_no_pycache(errors)
    check_markdown_links(errors)
    check_roundtrip_and_tamper(errors)
    check_runner_dryrun(errors)

    if errors:
        print("[VALIDATE_FAIL]")
        for e in errors:
            print("  -", e)
        return 1

    print(
        f"[VALIDATE_OK] {len(required_files)} file wajib, {len(json_files)} JSON, "
        "0 path absolut, 0 broken link, 0 __pycache__, 0 secret, "
        "round-trip+tamper SHA-256 OK, 4 provider dry-run OK."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
