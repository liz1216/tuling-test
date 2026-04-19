"""
Quick API key connectivity test.
Run before the main study to confirm all three providers are reachable.

Usage:
  source .venv/bin/activate
  export OPENAI_API_KEY='sk-...'
  export GOOGLE_API_KEY='AIza...'
  export DEEPSEEK_API_KEY='sk-...'
  python scripts/test_keys.py
"""

import os, sys

TEST_MSG = 'Reply with exactly this JSON and nothing else: {"status": "ok"}'

# ── OpenAI ────────────────────────────────────────────────────────────────────
def test_openai():
    import httpx, openai
    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
    http_client = httpx.Client(proxy=proxy) if proxy else None
    client = openai.OpenAI(
        api_key=os.environ["OPENAI_API_KEY"],
        http_client=http_client,
    )
    r = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": TEST_MSG}],
        max_tokens=30,
    )
    return r.choices[0].message.content.strip()


# ── Gemini  (new google-genai SDK) ────────────────────────────────────────────
def test_gemini():
    from google import genai
    client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])
    r = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=TEST_MSG,
    )
    return r.text.strip()


# ── DeepSeek (OpenAI-compatible) ──────────────────────────────────────────────
def test_deepseek():
    import httpx, openai
    proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
    http_client = httpx.Client(proxy=proxy) if proxy else None
    client = openai.OpenAI(
        api_key=os.environ["DEEPSEEK_API_KEY"],
        base_url="https://api.deepseek.com/v1",
        http_client=http_client,
    )
    r = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": TEST_MSG}],
        max_tokens=30,
    )
    return r.choices[0].message.content.strip()


TESTS = [
    ("OpenAI   (gpt-4o-mini)     ", "OPENAI_API_KEY",  test_openai),
    ("Gemini   (gemini-2.0-flash)", "GOOGLE_API_KEY",   test_gemini),
    ("DeepSeek (deepseek-chat)   ", "DEEPSEEK_API_KEY", test_deepseek),
]

print("\n── API Key Connectivity Test ──────────────────────────────")
all_ok = True

for label, env_var, fn in TESTS:
    if not os.environ.get(env_var):
        print(f"  {label}  SKIP   ({env_var} not set)")
        continue
    print(f"  {label}  ...", end=" ", flush=True)
    try:
        out = fn()
        print(f"OK    {out[:80]}")
    except Exception as e:
        print(f"FAIL  {type(e).__name__}: {str(e)[:120]}")
        all_ok = False

print("──────────────────────────────────────────────────────────")
if all_ok:
    print("  All providers reachable. Ready to run elicitation.\n")
else:
    print("  Some providers failed — see fix guide below.\n")
    sys.exit(1)
