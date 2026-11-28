"""Assignment 2: safe, sequential API smoke test with file caching.

Makes at most two endpoint requests on first success, and no repeat calls
when a corresponding successful response is already cached.
"""
from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
base_url = (os.getenv("RAG_BASE_URL") or "").strip().rstrip("/")
api_key = (os.getenv("RAG_API_KEY") or "").strip()

if not base_url or not api_key:
    raise SystemExit(
        "Missing RAG_BASE_URL or RAG_API_KEY. Copy .env.example to .env "
        "and fill the two fields from assignment-2.md."
    )

HEADERS = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
}

QUESTION = "What is WOLF?"
TESTS = [
    ("retrieval", "/v1/context", {"query": QUESTION}),
    (
        "generation",
        "/v1/chat/completions",
        {"messages": [{"role": "user", "content": QUESTION}]},
    ),
]

OUT_DIR = ROOT / "raw_responses"
OUT_DIR.mkdir(exist_ok=True)

for name, route, payload in TESTS:
    target = OUT_DIR / f"smoke_{name}.json"
    if target.exists():
        print(f"CACHED: {target.name} (no API request made)")
        continue

    print(f"Testing {route} ...")
    start = time.perf_counter()
    try:
        response = requests.post(
            base_url + route, headers=HEADERS, json=payload, timeout=90
        )
    except requests.RequestException as exc:
        print(f"Network error ({type(exc).__name__}). Check network/VPN/URL.")
        break

    duration = round(time.perf_counter() - start, 3)
    print(f"HTTP {response.status_code}; latency = {duration} seconds")

    if response.status_code in (429, 502):
        print("Temporary API error: stop and wait a few seconds before rerunning.")
        break
    if not response.ok:
        print("The request failed. Check URL and private credentials; do not post keys.")
        break

    try:
        body = response.json()
    except ValueError:
        print("Expected JSON but received a non-JSON response. Stop and inspect.")
        break

    result = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "question": QUESTION,
        "route": route,
        "http_status": response.status_code,
        "latency_seconds": duration,
        "response": body,
    }
    target.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved: {target.relative_to(ROOT)}")

print("Smoke test completed. No additional requests were sent.")
