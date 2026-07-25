"""One-time data fetch for the PQC Readiness Monitor.

Pulls every external source ONCE and saves the raw responses to data/raw/.
This script is never imported by the dashboard (app.py); graders can run the
app without any token because the processed CSVs are committed.

Sources:
  1. Cloudflare Radar API (requires CLOUDFLARE_API_TOKEN in .env or env):
     - Client-side PQ adoption: /radar/http/timeseries_groups/post_quantum
       (global + 8 locations, 52 weeks, weekly, CSV). The API rejects
       aggInterval=1d over a 52w range ("aggregation interval is too low
       for date range"), so 1w is the finest allowed granularity.
     - Origin-side PQ support: /radar/post_quantum/origin/timeseries_groups/
       key_agreement (JSON, so result.meta confidence info is preserved).
  2. liboqs continuous benchmarking (no token needed):
     https://open-quantum-safe.github.io/liboqs/dev/bench/data.js
     (the open-quantum-safe/profiling repo is deprecated; this is the
     project's current benchmark publication, built by GitHub Actions).

If an endpoint returns 404 the attempted URL is printed and the script
continues. Data is never fabricated.
"""

import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

API_BASE = "https://api.cloudflare.com/client/v4"
LOCATIONS = ["US", "IL", "DE", "JP", "BR", "GB", "IN", "AU", "CN"]
LIBOQS_BENCH_URL = "https://open-quantum-safe.github.io/liboqs/dev/bench/data.js"

TIMEOUT = 60


def save(path: Path, content: bytes) -> None:
    path.write_bytes(content)
    print(f"  saved {path.relative_to(ROOT)} ({len(content):,} bytes)")


def radar_get(url: str, params: dict, token: str) -> requests.Response | None:
    """GET a Radar endpoint; on 404 print the attempted URL and return None.

    Any other HTTP error aborts with the API's own error body, which names
    the exact problem (invalid token, bad parameter, ...) instead of a bare
    traceback.
    """
    resp = requests.get(
        url,
        params=params,
        headers={"Authorization": f"Bearer {token}"},
        timeout=TIMEOUT,
    )
    if resp.status_code == 404:
        print(f"  WARNING: 404 Not Found for {resp.url} — skipping, "
              "data will NOT be fabricated")
        return None
    if not resp.ok:
        sys.exit(
            f"\nERROR: Cloudflare Radar returned HTTP {resp.status_code} for\n"
            f"  {resp.url}\n"
            f"API response: {resp.text[:500]}\n"
            "If this mentions an invalid token, check CLOUDFLARE_API_TOKEN "
            "in .env\n(and make sure no different value is exported in your "
            "shell)."
        )
    return resp


def fetch_radar_client(token: str) -> None:
    """Client-side PQ key-agreement adoption, global + per-location CSVs."""
    url = f"{API_BASE}/radar/http/timeseries_groups/post_quantum"
    base_params = {"dateRange": "52w", "aggInterval": "1w", "format": "csv"}

    print("Fetching Cloudflare Radar client adoption (CSV)...")
    for name in ["global"] + LOCATIONS:
        params = dict(base_params)
        if name != "global":
            params["location"] = name
        resp = radar_get(url, params, token)
        if resp is not None:
            save(RAW_DIR / f"radar_client_{name}.csv", resp.content)

    # The CSV format does not carry result.meta; fetch the global series once
    # as JSON purely to preserve the confidence/methodology metadata.
    print("Fetching client adoption metadata (JSON, preserves result.meta)...")
    params = {"dateRange": "52w", "aggInterval": "1w", "format": "json"}
    resp = radar_get(url, params, token)
    if resp is not None:
        save(RAW_DIR / "radar_client_global.json", resp.content)


def fetch_radar_origin(token: str) -> None:
    """Origin-side PQ key-agreement support (Cloudflare TLS scans), JSON."""
    url = f"{API_BASE}/radar/post_quantum/origin/timeseries_groups/key_agreement"
    params = {"dateRange": "52w", "format": "json"}

    print("Fetching Cloudflare Radar origin PQ support (JSON)...")
    resp = radar_get(url, params, token)
    if resp is not None:
        save(RAW_DIR / "radar_origin_key_agreement.json", resp.content)


def fetch_liboqs() -> None:
    """liboqs continuous benchmarking results (public, no token needed)."""
    print("Fetching liboqs continuous benchmarking data...")
    resp = requests.get(LIBOQS_BENCH_URL, timeout=TIMEOUT)
    resp.raise_for_status()
    save(RAW_DIR / "liboqs_bench_data.js", resp.content)


def main() -> None:
    # override=True: the project .env is the single source of truth, so a
    # stale CLOUDFLARE_API_TOKEN exported in the shell cannot shadow it.
    load_dotenv(ROOT / ".env", override=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    fetch_liboqs()

    token = os.getenv("CLOUDFLARE_API_TOKEN")
    if not token:
        sys.exit(
            "\nERROR: CLOUDFLARE_API_TOKEN is not set.\n"
            "The Cloudflare Radar fetch was skipped (liboqs data was saved).\n"
            "Fix: copy .env.example to .env and set CLOUDFLARE_API_TOKEN, or\n"
            "export it in your shell, then re-run: python scripts/fetch_data.py\n"
            "Note: the dashboard itself never needs this token."
        )

    fetch_radar_client(token)
    fetch_radar_origin(token)
    print("\nDone. Raw files are in data/raw/. "
          "Next: python scripts/transform.py")


if __name__ == "__main__":
    main()
