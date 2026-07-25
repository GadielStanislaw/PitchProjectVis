# Data provenance

All dashboard data is frozen in `data/processed/`; the app performs zero
network calls. Raw API responses are kept in `data/raw/` for auditability.

## data/processed/adoption.csv

Tidy time series: `[date, location, side, share_pct]`.

- **side = client** — share of HTTPS requests reaching Cloudflare that were
  established with post-quantum key agreement.
  - Source: Cloudflare Radar API
  - URL: `https://api.cloudflare.com/client/v4/radar/http/timeseries_groups/post_quantum`
    (`dateRange=52w`, `aggInterval=1w`, global + US, IL, DE, JP, BR, GB, IN, AU, CN;
    the API rejects daily aggregation over a 52-week range, weekly is the
    finest allowed granularity)
  - Fetch date: 2026-07-14
  - License: CC BY-NC 4.0 (Cloudflare Radar data)
- **side = origin** — share of scanned TLS 1.3-capable origin servers
  supporting the X25519MLKEM768 key agreement (Cloudflare daily TLS scans);
  global only, the endpoint has no location dimension.
  - Source: Cloudflare Radar API
  - URL: `https://api.cloudflare.com/client/v4/radar/post_quantum/origin/timeseries_groups/key_agreement`
    (`dateRange=52w`; the endpoint returns daily scan results)
  - Fetch date: 2026-07-14
  - License: CC BY-NC 4.0 (Cloudflare Radar data)

Raw files: `data/raw/radar_client_*.csv`, `data/raw/radar_client_global.json`
(kept in JSON form to preserve `result.meta` confidence/methodology info),
`data/raw/radar_origin_key_agreement.json`.

## data/processed/algo_speed.csv

Tidy per-operation performance: `[algorithm, family, type, operation,
cycles_per_op, ops_per_sec, source]`.

- Source: liboqs continuous benchmarking (Open Quantum Safe project).
  The `open-quantum-safe/profiling` repository is deprecated; benchmarks are
  now published by GitHub Actions from `open-quantum-safe/liboqs`.
- URL: `https://open-quantum-safe.github.io/liboqs/dev/bench/data.js`
- Fetch date: 2026-07-14
- License: MIT (liboqs)
- Caveats: values are CPU **cycles per operation** measured on x86_64 GitHub
  Actions (Azure) runners and are hardware-dependent. `ops_per_sec` is an
  estimate derived at a documented nominal 3.0 GHz clock (the benchmark does
  not publish wall-clock rates). Latest run per algorithm is used; run dates
  are recorded in the `source` column.

Raw file: `data/raw/liboqs_bench_data.js`.

## data/processed/algo_sizes.csv

Hand-written from the published standards (no API):

- ML-KEM-768: FIPS 203, Table 3 — <https://doi.org/10.6028/NIST.FIPS.203>
- ML-DSA-65: FIPS 204, Table 2 — <https://doi.org/10.6028/NIST.FIPS.204>
- SPHINCS+-128s (SLH-DSA-SHA2-128s): FIPS 205, Table 9 —
  <https://doi.org/10.6028/NIST.FIPS.205>
- Falcon-512: Falcon round-3 specification (padded signature format);
  FN-DSA standardization pending — <https://falcon-sign.info/>
- RSA-2048: PKCS#1 v2.2 / RFC 8017 (modulus-size raw values)
- ECDSA-P256: FIPS 186-5 (raw x||y key, raw r||s signature)

Every value is marked `TODO-verify` in the CSV pending manual verification
against the cited documents.

## Dashboard-only constants (not CSV-backed)

Two KPI values in `app.py` are hardcoded constants rather than derived from
`data/processed/`, since they are single scalar facts, not time series:

- **Days to CNSA 2.0 deadline** — counts down to 2030-01-01, the date by which
  NSA's CNSA 2.0 suite requires exclusive use of PQC for software/firmware
  signing and networking equipment on National Security Systems (cloud/OS/web
  systems follow by 2033). Source: NSA CNSA 2.0 timeline —
  <https://media.defense.gov/2025/May/30/2003728741/-1/-1/0/CSA_CNSA_2.0_ALGORITHMS.PDF>
- **NIST-standardized PQ algorithms = 3** — ML-KEM (FIPS 203), ML-DSA (FIPS
  204), SLH-DSA (FIPS 205), all finalized August 2024.

`LOCATION_LATLON` in `app.py` (country centroid coordinates for the map
marker positions) is plotting metadata, not a sourced fact.
