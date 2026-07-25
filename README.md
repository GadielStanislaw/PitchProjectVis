# PQC Readiness Monitor

Placeholder README — replaced by the author's own project README.

Quick start:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The dashboard reads only `data/processed/` (no network, no token needed).
To re-fetch raw data (optional): copy `.env.example` to `.env`, set
`CLOUDFLARE_API_TOKEN`, then run `python scripts/fetch_data.py` followed by
`python scripts/transform.py`.
