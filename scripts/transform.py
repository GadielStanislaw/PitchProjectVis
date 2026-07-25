"""Transform raw fetched data into tidy CSVs for the dashboard.

Reads data/raw/ (produced by scripts/fetch_data.py) and writes
data/processed/. Never fetches anything from the network.

Outputs:
  - data/processed/adoption.csv   tidy: [date, location, side, share_pct]
      side = "client" (share of HTTPS requests to Cloudflare negotiated with
      a PQ key agreement) or "origin" (share of scanned TLS 1.3 origins
      supporting X25519MLKEM768). Origin data is global only — the Radar
      origin endpoint has no location dimension.
  - data/processed/algo_speed.csv tidy: [algorithm, family, type, operation,
      cycles_per_op, ops_per_sec, source]
      cycles_per_op is the measured value from liboqs continuous
      benchmarking; ops_per_sec is derived as ASSUMED_CPU_GHZ / cycles and
      is an ESTIMATE (the benchmark publishes cycles, not wall-clock rates).

data/processed/algo_sizes.csv is hand-written (FIPS 203/204/205 values) and
is intentionally NOT touched by this script.

Missing raw files produce a warning and are skipped — nothing is fabricated.
"""

import json
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"

LOCATIONS = ["US", "IL", "DE", "JP", "BR", "GB", "IN", "AU", "CN"]

# liboqs continuous benchmarking reports CPU cycles per operation on GitHub
# Actions runners; it does not publish wall-clock rates. ops_per_sec is
# derived at a documented nominal clock so the dashboard can show a rate.
ASSUMED_CPU_GHZ = 3.0

# benchmark entry name -> (dashboard name, type); dashboard names must match
# algorithm names in algo_sizes.csv so the trade-off view can join them.
LIBOQS_ALGORITHMS = {
    "ML-KEM-768": ("ML-KEM-768", "KEM"),
    "ML-DSA-65": ("ML-DSA-65", "signature"),
    "Falcon-512": ("Falcon-512", "signature"),
    "SPHINCS+-SHA2-128s-simple": ("SPHINCS+-128s", "signature"),
}

# benchmark operation labels -> tidy operation names
OPERATION_NAMES = {"keygen": "keygen", "keypair": "keygen", "encaps": "encaps",
                   "decaps": "decaps", "sign": "sign", "verify": "verify"}


def warn_missing(path: Path) -> bool:
    if not path.exists():
        print(f"  WARNING: {path.relative_to(ROOT)} not found — skipped")
        return True
    return False


def find_column(columns, must_contain: str, must_not_contain: str = None):
    """Return the first column whose name contains must_contain
    (case-insensitive, ignoring whitespace — Radar CSV headers come with
    letter-spaced names like "Serie_0  S U P P O R T E D"), optionally
    excluding names with must_not_contain."""
    for col in columns:
        normalized = col.upper().replace(" ", "")
        if must_contain in normalized:
            if must_not_contain and must_not_contain in normalized:
                continue
            return col
    return None


def tidy_client_csv(path: Path, location: str) -> pd.DataFrame | None:
    """Parse one Radar client-adoption CSV into tidy rows."""
    df = pd.read_csv(path)
    time_col = find_column(df.columns, "TIME") or find_column(df.columns, "DATE")
    supported_col = find_column(df.columns, "SUPPORTED", must_not_contain="NOT")
    if time_col is None or supported_col is None:
        print(f"  WARNING: unexpected columns in {path.name}: "
              f"{list(df.columns)} — skipped")
        return None
    out = pd.DataFrame({
        "date": pd.to_datetime(df[time_col], utc=True, format="mixed").dt.date,
        "location": location,
        "side": "client",
        "share_pct": pd.to_numeric(df[supported_col], errors="coerce"),
    })
    return out.dropna(subset=["share_pct"])


def tidy_origin_json(path: Path) -> pd.DataFrame | None:
    """Parse the Radar origin key-agreement JSON into tidy rows (global)."""
    payload = json.loads(path.read_text())
    result = payload.get("result", {})
    # find the serie object: a dict that contains a "timestamps" array
    serie = next((v for v in result.values()
                  if isinstance(v, dict) and "timestamps" in v), None)
    if serie is None:
        print(f"  WARNING: no timeseries found in {path.name} — skipped")
        return None
    pq_keys = [k for k in serie if "MLKEM" in k.upper().replace("-", "")]
    if not pq_keys:
        print(f"  WARNING: no ML-KEM series in {path.name} "
              f"(series: {list(serie)}) — skipped")
        return None
    if len(pq_keys) > 1:
        print(f"  NOTE: multiple PQ series {pq_keys}; summing their shares")
    share = sum(
        (pd.to_numeric(pd.Series(serie[k]), errors="coerce") for k in pq_keys),
        start=pd.Series(0.0, index=range(len(serie["timestamps"]))),
    )
    out = pd.DataFrame({
        "date": pd.to_datetime(serie["timestamps"], utc=True,
                               format="mixed").date,
        "location": "global",
        "side": "origin",
        "share_pct": share,
    })
    return out.dropna(subset=["share_pct"])


def build_adoption() -> None:
    frames = []
    for name in ["global"] + LOCATIONS:
        path = RAW_DIR / f"radar_client_{name}.csv"
        if warn_missing(path):
            continue
        tidy = tidy_client_csv(path, name)
        if tidy is not None:
            frames.append(tidy)

    origin_path = RAW_DIR / "radar_origin_key_agreement.json"
    if not warn_missing(origin_path):
        tidy = tidy_origin_json(origin_path)
        if tidy is not None:
            frames.append(tidy)

    if not frames:
        print("  adoption.csv NOT written (no raw Radar data present)")
        return
    adoption = pd.concat(frames, ignore_index=True)
    adoption = adoption.sort_values(["side", "location", "date"])
    adoption.to_csv(OUT_DIR / "adoption.csv", index=False)
    print(f"  wrote data/processed/adoption.csv ({len(adoption)} rows)")


def build_algo_speed() -> None:
    path = RAW_DIR / "liboqs_bench_data.js"
    if warn_missing(path):
        return
    text = path.read_text()
    data = json.loads(text[text.index("{"):].rstrip().rstrip(";"))

    rows = []
    for bench_name, (algorithm, algo_type) in LIBOQS_ALGORITHMS.items():
        entries = data["entries"].get(bench_name)
        if not entries:
            print(f"  WARNING: {bench_name} not found in benchmark data")
            continue
        latest = max(entries, key=lambda e: e["commit"]["timestamp"])
        bench_date = latest["commit"]["timestamp"][:10]
        for bench in latest["benches"]:
            # bench names look like "ML-KEM-768 keygen"
            operation_label = bench["name"].replace(bench_name, "").strip()
            operation = OPERATION_NAMES.get(operation_label.lower())
            if operation is None or bench["unit"] != "cycles":
                print(f"  WARNING: skipping unrecognized bench "
                      f"'{bench['name']}' ({bench['unit']})")
                continue
            cycles = float(bench["value"])
            rows.append({
                "algorithm": algorithm,
                "family": "pq",
                "type": algo_type,
                "operation": operation,
                "cycles_per_op": cycles,
                "ops_per_sec": round(ASSUMED_CPU_GHZ * 1e9 / cycles, 1),
                "source": (f"liboqs continuous benchmarking, run {bench_date}"
                           f" (x86_64 GitHub Actions runner); ops/sec"
                           f" estimated at {ASSUMED_CPU_GHZ} GHz"),
            })
    if not rows:
        print("  algo_speed.csv NOT written (no benchmark rows extracted)")
        return
    speed = pd.DataFrame(rows)
    speed.to_csv(OUT_DIR / "algo_speed.csv", index=False)
    print(f"  wrote data/processed/algo_speed.csv ({len(speed)} rows)")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("Transforming raw data -> data/processed/ ...")
    build_adoption()
    build_algo_speed()
    print("Done. (algo_sizes.csv is hand-maintained and untouched.)")


if __name__ == "__main__":
    main()
