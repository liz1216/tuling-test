"""
Machine-Likeness Criteria Elicitation Study
Batch API Runner  —  v2  (OpenAI + Gemini + DeepSeek)

Usage:
  # 1. activate venv
  source .venv/bin/activate

  # 2. set proxy (if needed)
  export https_proxy=http://127.0.0.1:7890
  export http_proxy=http://127.0.0.1:7890

  # 3. set API keys
  export OPENAI_API_KEY='sk-...'
  export GOOGLE_API_KEY='AIza...'
  export DEEPSEEK_API_KEY='sk-...'

  # 4. run
  python scripts/run_elicitation.py --pilot --dry-run   # preview
  python scripts/run_elicitation.py --pilot             # execute
  python scripts/run_elicitation.py --full              # full study
"""

import argparse
import csv
import json
import os
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

# ── local import ──────────────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent.parent))
from prompts.prompt_families import PROMPT_FAMILIES, build_messages

# ── output directory ──────────────────────────────────────────────────────────
DATA_DIR = Path(__file__).parent.parent / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# ─────────────────────────────────────────────────────────────────────────────
# MODEL REGISTRY
# Each entry: (provider, model_id, config_label, extra_kwargs)
#
# provider options: "openai" | "gemini" | "deepseek"
# DeepSeek uses the OpenAI-compatible SDK (same client, different base_url)
# ─────────────────────────────────────────────────────────────────────────────

MODEL_CONDITIONS = [

    # ── OpenAI ────────────────────────────────────────────────────────────────
    ("openai",   "gpt-4o",            "default",      {}),
    ("openai",   "gpt-4o",            "low_thinking",  {"temperature": 1.2}),
    ("openai",   "gpt-4o",            "high_thinking", {"temperature": 0.2}),
    ("openai",   "gpt-4o-mini",       "default",      {}),
    ("openai",   "gpt-4o-mini",       "low_thinking",  {"temperature": 1.2}),
    ("openai",   "gpt-4o-mini",       "high_thinking", {"temperature": 0.2}),

    # ── Google Gemini ──────────────────────────────────────────────────────────
    # gemini-2.0-flash-thinking-exp supports explicit thinking mode
    ("gemini",   "gemini-2.0-flash",              "default",      {}),
    ("gemini",   "gemini-2.0-flash",              "low_thinking",  {"temperature": 1.0}),
    ("gemini",   "gemini-2.0-flash",              "high_thinking", {"temperature": 0.1}),
    ("gemini",   "gemini-2.0-flash-lite",         "default",      {}),
    ("gemini",   "gemini-2.0-flash-lite",         "low_thinking",  {"temperature": 1.0}),
    ("gemini",   "gemini-1.5-pro",                "default",      {}),

    # ── DeepSeek ──────────────────────────────────────────────────────────────
    # deepseek-chat  = DeepSeek-V3  (fast, cheap, very capable)
    # deepseek-reasoner = DeepSeek-R1 (slow, uses chain-of-thought)
    ("deepseek", "deepseek-chat",     "default",      {}),
    ("deepseek", "deepseek-chat",     "low_thinking",  {"temperature": 1.3}),
    ("deepseek", "deepseek-chat",     "high_thinking", {"temperature": 0.0}),
    ("deepseek", "deepseek-reasoner", "default",      {}),
    ("deepseek", "deepseek-reasoner", "high_thinking", {"temperature": 0.0}),

]

# ── Pilot subset (one representative per family, 3 model families) ────────────
PILOT_CONDITIONS = [
    ("openai",   "gpt-4o",        "default",      {}),
    ("openai",   "gpt-4o",        "high_thinking", {"temperature": 0.2}),
    ("gemini",   "gemini-2.0-flash", "default",   {}),
    ("gemini",   "gemini-2.0-flash", "high_thinking", {"temperature": 0.1}),
    ("deepseek", "deepseek-chat", "default",      {}),
    ("deepseek", "deepseek-chat", "high_thinking", {"temperature": 0.0}),
]

PILOT_FAMILIES = [
    "F1_open_enumeration",
    "F2_reverse_enumeration",
    "F3_ranking_weighting",
    "F6_overperformance",
]


# ─────────────────────────────────────────────────────────────────────────────
# PROXY HELPER
# Reads http_proxy / https_proxy from environment and passes to httpx/requests.
# Most Python HTTP clients honour these env vars automatically, but we set
# them explicitly too so nothing is missed.
# ─────────────────────────────────────────────────────────────────────────────

def _httpx_client():
    """Return an httpx.Client configured with proxy if env vars are set."""
    import httpx
    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
    return httpx.Client(proxy=proxy) if proxy else None


# ─────────────────────────────────────────────────────────────────────────────
# PROVIDER ADAPTERS
# ─────────────────────────────────────────────────────────────────────────────

def call_openai(model_id: str, messages: list[dict], kwargs: dict) -> str:
    """OpenAI chat completions."""
    import openai
    client = openai.OpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        http_client=_httpx_client(),
    )
    params = dict(model=model_id, messages=messages, **kwargs)
    response = client.chat.completions.create(**params)
    return response.choices[0].message.content


def call_gemini(model_id: str, messages: list[dict], kwargs: dict) -> str:
    """Google Gemini via new google-genai SDK."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

    system = next((m["content"] for m in messages if m["role"] == "system"), "")
    user   = next((m["content"] for m in messages if m["role"] == "user"),   "")

    # Build config only with keys the new SDK accepts
    allowed = {"temperature", "max_output_tokens", "top_p", "top_k"}
    cfg_kwargs = {k: v for k, v in kwargs.items() if k in allowed}
    config = types.GenerateContentConfig(
        system_instruction=system,
        **cfg_kwargs,
    ) if (system or cfg_kwargs) else None

    gen_kwargs = {"model": model_id, "contents": user}
    if config:
        gen_kwargs["config"] = config

    response = client.models.generate_content(**gen_kwargs)
    return response.text


def call_deepseek(model_id: str, messages: list[dict], kwargs: dict) -> str:
    """DeepSeek via OpenAI-compatible API."""
    import openai
    client = openai.OpenAI(
        api_key=os.environ["DEEPSEEK_API_KEY"],
        base_url="https://api.deepseek.com/v1",
        http_client=_httpx_client(),
    )
    # deepseek-reasoner does not support temperature
    if model_id == "deepseek-reasoner":
        kwargs = {k: v for k, v in kwargs.items() if k != "temperature"}

    params = dict(model=model_id, messages=messages, **kwargs)
    response = client.chat.completions.create(**params)
    return response.choices[0].message.content


PROVIDERS = {
    "openai":   call_openai,
    "gemini":   call_gemini,
    "deepseek": call_deepseek,
}


# ─────────────────────────────────────────────────────────────────────────────
# CORE RUN FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def run_one(provider: str, model_id: str, config: str, kwargs: dict,
            family_key: str, variant_index: int, repeat: int) -> dict:
    messages      = build_messages(family_key, variant_index)
    condition_id  = f"{provider}__{model_id}__{config}"
    variant_id    = f"v{variant_index + 1}"
    ts            = datetime.utcnow().isoformat()

    raw_text       = ""
    parsed_payload = None
    error          = None

    try:
        raw_text = PROVIDERS[provider](model_id, messages, kwargs)
        parsed_payload = json.loads(raw_text)
        parsed_payload["model_condition"] = condition_id
        parsed_payload["prompt_family"]   = family_key
        parsed_payload["prompt_variant"]  = variant_id
    except json.JSONDecodeError:
        error = "JSON_PARSE_ERROR"
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
        traceback.print_exc()

    return {
        "run_id":         f"{condition_id}__{family_key}__{variant_id}__r{repeat}",
        "provider":       provider,
        "model_id":       model_id,
        "config":         config,
        "family_key":     family_key,
        "variant_index":  variant_index,
        "variant_id":     variant_id,
        "repeat":         repeat,
        "timestamp_utc":  ts,
        "error":          error,
        "raw_text":       raw_text,
        "parsed_payload": parsed_payload,
    }


def save_record(record: dict) -> Path:
    out_path = DATA_DIR / f"{record['run_id']}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
    return out_path


# ─────────────────────────────────────────────────────────────────────────────
# MANIFEST CSV
# ─────────────────────────────────────────────────────────────────────────────

MANIFEST_PATH   = DATA_DIR.parent / "manifest.csv"
MANIFEST_FIELDS = ["run_id", "provider", "model_id", "config", "family_key",
                   "variant_id", "repeat", "timestamp_utc", "error", "file_path"]


def append_manifest(record: dict, fp: Path):
    write_header = not MANIFEST_PATH.exists()
    with open(MANIFEST_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MANIFEST_FIELDS)
        if write_header:
            w.writeheader()
        w.writerow({
            "run_id":        record["run_id"],
            "provider":      record["provider"],
            "model_id":      record["model_id"],
            "config":        record["config"],
            "family_key":    record["family_key"],
            "variant_id":    record["variant_id"],
            "repeat":        record["repeat"],
            "timestamp_utc": record["timestamp_utc"],
            "error":         record["error"] or "",
            "file_path":     str(fp),
        })


# ─────────────────────────────────────────────────────────────────────────────
# KEY CHECKER  —  warn before spending money
# ─────────────────────────────────────────────────────────────────────────────

def check_keys(conditions: list):
    needed = {p for p, *_ in conditions}
    key_map = {
        "openai":   "OPENAI_API_KEY",
        "gemini":   "GOOGLE_API_KEY",
        "deepseek": "DEEPSEEK_API_KEY",
    }
    missing = [key_map[p] for p in needed if not os.environ.get(key_map[p])]
    if missing:
        print("\n[ERROR] Missing API keys:")
        for k in missing:
            print(f"  export {k}='your-key-here'")
        sys.exit(1)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--pilot", action="store_true",
                      help="Pilot: 6 conditions × 4 families × 3 variants × 2 repeats = 144 calls")
    mode.add_argument("--full",  action="store_true",
                      help="Full: all conditions × 6 families × 3 variants × 3 repeats")
    parser.add_argument("--families", nargs="+", default=None,
                        help="Restrict to specific family keys, e.g. F1_open_enumeration F2_reverse_enumeration")
    parser.add_argument("--repeats", type=int, default=None,
                        help="Override number of repeats per call")
    parser.add_argument("--delay",   type=float, default=2.0,
                        help="Seconds between API calls (default 2.0)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print planned calls without executing")
    args = parser.parse_args()

    # ── choose conditions ─────────────────────────────────────────────────────
    conditions = PILOT_CONDITIONS if args.pilot else MODEL_CONDITIONS
    families   = args.families or (PILOT_FAMILIES if args.pilot else list(PROMPT_FAMILIES.keys()))
    repeats    = args.repeats  or (2             if args.pilot else 3)

    # ── build plan ────────────────────────────────────────────────────────────
    plan = []
    for (provider, model_id, config, kwargs) in conditions:
        for fk in families:
            if fk not in PROMPT_FAMILIES:
                print(f"[WARN] Unknown family key '{fk}' — skipping")
                continue
            n_variants = len(PROMPT_FAMILIES[fk]["variants"])
            for vi in range(n_variants):
                for r in range(1, repeats + 1):
                    plan.append((provider, model_id, config, kwargs, fk, vi, r))

    total = len(plan)
    print(f"\nPlanned calls: {total}")
    if args.pilot:
        print(f"Mode: PILOT  ({len(conditions)} conditions × {len(families)} families × 3 variants × {repeats} repeats)")
    else:
        print(f"Mode: FULL   ({len(conditions)} conditions × {len(families)} families × 3 variants × {repeats} repeats)")
    print(f"Output dir:   {DATA_DIR}\n")

    # ── dry run ───────────────────────────────────────────────────────────────
    if args.dry_run:
        for i, (prov, mid, cfg, _, fk, vi, r) in enumerate(plan, 1):
            print(f"  {i:4d}.  {prov:10s} {mid:35s} {cfg:15s}  {fk}  v{vi+1}  r{r}")
        return

    # ── check keys before starting ────────────────────────────────────────────
    check_keys(conditions)

    # ── execute ───────────────────────────────────────────────────────────────
    errors = 0
    for i, (provider, model_id, config, kwargs, fk, vi, r) in enumerate(plan, 1):
        label = f"[{i}/{total}]  {provider}/{model_id}/{config}  {fk} v{vi+1} r{r}"
        print(label, end=" ... ", flush=True)
        record = run_one(provider, model_id, config, kwargs, fk, vi, r)
        fp = save_record(record)
        append_manifest(record, fp)
        if record["error"]:
            print(f"ERROR: {record['error']}")
            errors += 1
        else:
            print("ok")
        if i < total:
            time.sleep(args.delay)

    print(f"\n{'─'*60}")
    print(f"Done.  {total - errors}/{total} successful.")
    if errors:
        print(f"       {errors} errors — check manifest.csv for details.")
    print(f"Manifest: {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
