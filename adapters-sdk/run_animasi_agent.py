#!/usr/bin/env python3
"""Runner CLI lintas AI (Claude, Gemini, GPT, DeepSeek) untuk Animasi Studio Free & Pro.

Zero external dependencies (hanya Python stdlib). Tidak pernah menyimpan atau mencetak API key.

Contoh uji tanpa biaya token:
  python run_animasi_agent.py --provider deepseek --tier free --mode blender-3d --render-target vps-pack --brief "Turntable 3D botol kopi" --dry-run
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

SDK_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SDK_DIR.parent
PROVIDERS_PATH = SDK_DIR / "providers.json"

MODE_ALIASES = {
    "blender-3d": {"free": "blender-3d-bpy", "pro": "blender-3d"},
    "blender-3d-bpy": {"free": "blender-3d-bpy", "pro": "blender-3d"},
    "anidoodle-32": {"free": "anidoodle-32-lite", "pro": "anidoodle-32"},
    "anidoodle-32-lite": {"free": "anidoodle-32-lite", "pro": "anidoodle-32"},
}


def normalize_mode(mode: str, tier: str) -> str:
    if mode in MODE_ALIASES:
        return MODE_ALIASES[mode][tier]
    return mode


def load_providers() -> dict:
    return json.loads(PROVIDERS_PATH.read_text(encoding="utf-8"))["providers"]


def resolve_api_key(env_names: list[str]) -> tuple[str | None, str | None]:
    for name in env_names:
        val = os.environ.get(name, "").strip()
        if val:
            return val, name
    return None, None


def build_anthropic_messages_url(base_url: str) -> str:
    cleaned = base_url.strip().rstrip("/")
    if cleaned.endswith("/v1/messages"):
        return cleaned
    if cleaned.endswith("/v1"):
        return f"{cleaned}/messages"
    return f"{cleaned}/v1/messages"


def resolve_pkg_dir(tier: str) -> Path:
    # Mode salinan portabel (adapters-sdk/ disalin ke dalam folder edisi)
    if (PLUGIN_ROOT / "SKILL.md").is_file():
        return PLUGIN_ROOT
    # Mode repo suite (adapters-sdk/ sejajar dengan animasi-studio-free/ & animasi-studio-pro/)
    return PLUGIN_ROOT / ("animasi-studio-free" if tier == "free" else "animasi-studio-pro")


def build_system_prompt(tier: str, mode: str, render_target: str) -> str:
    resolved_mode = normalize_mode(mode, tier)
    pkg_dir = resolve_pkg_dir(tier)
    extra_parts = [(pkg_dir / "SKILL.md").read_text(encoding="utf-8")]

    # Muat katalog gaya & routing agar prompt Pro/Free memiliki konteks lengkap
    katalog = PLUGIN_ROOT / "shared" / "references" / "katalog-gaya-terpadu.md"
    if katalog.exists():
        extra_parts.append(katalog.read_text(encoding="utf-8"))

    tier_ref = (
        pkg_dir / "references" / "mode-penuh-routing.md"
        if tier == "pro"
        else pkg_dir / "references" / "mode-ringan-2d.md"
    )
    if tier_ref.exists():
        extra_parts.append(tier_ref.read_text(encoding="utf-8"))

    if resolved_mode in {"blender-3d", "blender-3d-bpy"}:
        guide = PLUGIN_ROOT / "shared" / "references" / "blender-3d-guide.md"
        if guide.exists():
            extra_parts.append(guide.read_text(encoding="utf-8"))
    if render_target == "vps-pack":
        vps_guide = PLUGIN_ROOT / "shared" / "references" / "vps-to-local-render.md"
        if vps_guide.exists():
            extra_parts.append(vps_guide.read_text(encoding="utf-8"))

    directive = (
        f"\n\n---\nKonfigurasi sesi:\n"
        f"- Edisi aktif: {tier.upper()}\n"
        f"- Mode pilihan: {resolved_mode} (input: {mode})\n"
        f"- Target render: {render_target}\n"
        f"- **MODE NON-TOOL (TEKS LANGSUNG):** Kamu tidak memiliki akses tool/filesystem pada panggilan API ini. "
        f"JANGAN berhenti di kalimat pembuka seperti 'Saya akan membaca file...'. Langsung berikan jawaban akhir "
        f"yang lengkap, terstruktur, dan tuntas dalam Bahasa Indonesia.\n"
        f"- Jika target render adalah vps-pack, hasilkan struktur file kode lengkap dan perintah "
        f"`pack-for-local.py` untuk render lokal.\n"
    )
    return "\n\n".join(extra_parts) + directive


def http_post_json(url: str, headers: dict[str, str], payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **headers}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {exc.code}: {body[:500]}") from exc


def call_provider(cfg: dict, model: str, api_key: str, system_prompt: str, user_brief: str) -> str:
    proto = cfg["protocol"]
    base_url = os.environ.get(cfg["base_url_env"], cfg["default_base_url"]).rstrip("/")

    if proto == "anthropic_messages":
        url = build_anthropic_messages_url(base_url)
        headers = {"anthropic-version": "2023-06-01"}
        if os.environ.get("ANTHROPIC_AUTH_TOKEN") and not os.environ.get("ANTHROPIC_API_KEY"):
            headers["Authorization"] = f"Bearer {api_key}"
        else:
            headers["x-api-key"] = api_key
        res = http_post_json(
            url,
            headers,
            {
                "model": model,
                "max_tokens": 8192,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_brief}],
            },
        )
        text = "".join(b.get("text", "") for b in res.get("content", []) if b.get("type") == "text")
        stop_reason = res.get("stop_reason", "")
        if stop_reason == "tool_use":
            print("[WARN] Respons gateway berhenti pada stop_reason=tool_use (mode non-tool tidak mengeksekusi tool).", file=sys.stderr)
        elif len(text.strip()) < 160 and stop_reason:
            print(f"[WARN] Respons sangat singkat (len={len(text.strip())}, stop_reason={stop_reason}).", file=sys.stderr)
        return text

    if proto == "gemini_generate_content":
        url = f"{base_url}/models/{model}:generateContent?key={api_key}"
        res = http_post_json(
            url,
            {},
            {
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_brief}]}],
                "generationConfig": {"maxOutputTokens": 8192},
            },
        )
        cands = res.get("candidates", [])
        if not cands:
            return json.dumps(res, ensure_ascii=False)
        parts = cands[0].get("content", {}).get("parts", [])
        return "".join(p.get("text", "") for p in parts)

    if proto == "openai_chat":
        url = f"{base_url}/chat/completions"
        payload: dict = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_brief},
            ],
        }
        # deepseek-reasoner tidak menerima parameter temperature/top_p pada banyak endpoint
        if "reasoner" not in model.lower():
            payload["max_tokens"] = 8192
        res = http_post_json(url, {"Authorization": f"Bearer {api_key}"}, payload)
        msg = res["choices"][0]["message"]
        content = msg.get("content") or ""
        if not content.strip() and msg.get("reasoning_content"):
            content = msg["reasoning_content"]
        return content

    raise RuntimeError(f"Protokol tidak dikenal: {proto}")


def main() -> int:
    providers = load_providers()
    ap = argparse.ArgumentParser(description="Multi-LLM Runner untuk Animasi Studio (Free & Pro)")
    ap.add_argument("--provider", required=True, choices=sorted(providers.keys()))
    ap.add_argument("--tier", default="free", choices=["free", "pro"])
    ap.add_argument("--mode", default="auto", help="Mode animasi (mis. rid-2d-flat, blender-3d, teknika-3d, auto)")
    ap.add_argument("--render-target", default="local", choices=["local", "vps-pack"])
    ap.add_argument("--model", default="", help="Override nama model")
    ap.add_argument("--brief", default="", help="Permintaan/brief video dari user")
    ap.add_argument("--brief-file", default="", help="Path file teks berisi brief (aman untuk prompt panjang)")
    ap.add_argument("--out", default="", help="Opsional simpan jawaban ke file .md")
    ap.add_argument("--dry-run", action="store_true", help="Cek rakitan prompt & endpoint tanpa memanggil API")
    args = ap.parse_args()

    brief = args.brief
    if args.brief_file:
        brief = Path(args.brief_file).read_text(encoding="utf-8")
    if not brief.strip():
        ap.error("Isi --brief atau --brief-file.")

    cfg = providers[args.provider]
    model = args.model or cfg["models"][args.tier]
    base_url = os.environ.get(cfg["base_url_env"], cfg["default_base_url"]).rstrip("/")
    api_key, key_source = resolve_api_key(cfg["api_key_env"])
    resolved_mode = normalize_mode(args.mode, args.tier)
    sys_prompt = build_system_prompt(args.tier, args.mode, args.render_target)

    if args.dry_run:
        endpoint_preview = (
            build_anthropic_messages_url(base_url)
            if cfg["protocol"] == "anthropic_messages"
            else base_url
        )
        print("=== DRY RUN ANIMASI STUDIO MULTI-LLM ===")
        print(f"Provider     : {args.provider} ({cfg['label']})")
        print(f"Protocol     : {cfg['protocol']}")
        print(f"Endpoint     : {endpoint_preview}")
        print(f"Model        : {model}")
        print(f"Tier / Mode  : {args.tier} / {resolved_mode} (target: {args.render_target})")
        print(f"API Key Env  : {key_source or 'BELUM DISET (' + '/'.join(cfg['api_key_env']) + ')'}")
        print(f"System Chars : {len(sys_prompt)}")
        print(f"Brief        : {brief[:200]}{'...' if len(brief) > 200 else ''}")
        return 0

    if not api_key:
        print(
            f"ERROR: API key untuk '{args.provider}' belum terpasang di environment "
            f"({' atau '.join(cfg['api_key_env'])}). Gunakan --dry-run untuk uji lokal.",
            file=sys.stderr,
        )
        return 2

    output = call_provider(cfg, model, api_key, sys_prompt, brief)
    if args.out:
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output, encoding="utf-8")
        print(f"[OK] Disimpan ke {out_path} ({len(output)} chars)")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
