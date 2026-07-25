"""PQC Readiness Monitor — Streamlit dashboard.

Reads only data/processed/ (frozen CSVs); performs zero network calls. See
data/README.md for provenance of every figure shown here.
"""

from datetime import date
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed"

# --- palette (dark theme; mirrors .streamlit/config.toml) ---
BG = "#0a0d12"
CARD_BG = "#11151c"
INK_PRIMARY = "#f2f3f5"
INK_SECONDARY = "#9aa3b2"
INK_MUTED = "#6b7280"
GRID = "#1e242e"
TEAL = "#2dd9a8"
ORANGE = "#f0a94e"
CAT_BLUE, CAT_MAGENTA, CAT_YELLOW = "#4da3ff", "#f2789f", "#e8c15c"
CAT_VIOLET, CAT_RED, CAT_AQUA = "#9d8cf1", "#f2665f", "#39c0c9"
GRAY_CLASSICAL = "#6b7280"

LOCATIONS = ["AU", "BR", "DE", "IL", "GB", "IN", "JP", "US", "CN"]
CAT_GREEN = "#8bd450"
LOCATION_COLOR = dict(zip(LOCATIONS, [TEAL, CAT_BLUE, CAT_MAGENTA, CAT_YELLOW,
                                       CAT_AQUA, ORANGE, CAT_VIOLET, CAT_RED, CAT_GREEN]))
# Country centroids for the map marker positions only — not a sourced dataset.
LOCATION_LATLON = {
    "AU": (-25.27, 133.78), "BR": (-14.24, -51.93), "DE": (51.17, 10.45),
    "IL": (31.05, 34.85), "GB": (55.38, -3.44), "IN": (20.59, 78.96),
    "JP": (36.20, 138.25), "US": (37.09, -95.71), "CN": (35.86, 104.20),
}
ALGO_COLOR = {
    "ML-KEM-768": TEAL, "ML-DSA-65": CAT_BLUE,
    "Falcon-512": ORANGE, "SPHINCS+-128s": CAT_VIOLET,
}
OPERATION_COLOR = {"keygen": CAT_BLUE, "sign": ORANGE, "verify": TEAL,
                    "encaps": ORANGE, "decaps": TEAL}

FONT = dict(family="ui-monospace, 'SF Mono', 'Cascadia Code', monospace",
            color=INK_SECONDARY, size=12)

# NSA CNSA 2.0 timeline: software/firmware signing and networking equipment on
# National Security Systems must use CNSA 2.0 exclusively by 2030-01-01 (cloud/
# web/OS systems follow by 2033). See data/README.md for the citation.
CNSA2_DEADLINE = date(2030, 1, 1)
NIST_PQ_ALGO_COUNT = 3  # ML-KEM (FIPS 203), ML-DSA (FIPS 204), SLH-DSA (FIPS 205) — Aug 2024


def compact(n: float) -> str:
    n = float(n)
    for div, suf in [(1e9, "B"), (1e6, "M"), (1e3, "K")]:
        if abs(n) >= div:
            return f"{n / div:.1f}{suf}"
    return f"{n:,.0f}"


def style(fig: go.Figure, height: int = 340, hovermode: str = "x unified") -> go.Figure:
    fig.update_layout(
        height=height,
        plot_bgcolor=CARD_BG,
        paper_bgcolor=CARD_BG,
        font=FONT,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                    font=dict(color=INK_PRIMARY)),
        hovermode=hovermode,
    )
    fig.update_xaxes(showgrid=False, showline=True, linecolor=GRID, tickfont=dict(color=INK_MUTED))
    fig.update_yaxes(showgrid=True, gridcolor=GRID, gridwidth=1, zeroline=False,
                      tickfont=dict(color=INK_MUTED))
    return fig


@st.cache_data
def load_data():
    adoption = pd.read_csv(DATA / "adoption.csv", parse_dates=["date"])
    speed = pd.read_csv(DATA / "algo_speed.csv")
    sizes = pd.read_csv(DATA / "algo_sizes.csv")
    return adoption, speed, sizes


st.set_page_config(page_title="PQC Readiness Monitor", layout="wide", page_icon="🔐")

st.markdown(f"""
<style>
.stApp {{ background-color: {BG}; }}
.eyebrow {{ font-family: {FONT['family']}; font-size: 0.72rem; letter-spacing: 0.12em;
            color: {INK_MUTED}; text-transform: uppercase; margin-bottom: 0.2rem; }}
.kpi-value {{ font-size: 2.1rem; font-weight: 700; line-height: 1.15; color: {INK_PRIMARY}; }}
.kpi-caption {{ color: {INK_MUTED}; font-size: 0.8rem; margin-top: 0.15rem; }}
.headline {{ font-size: 1.15rem; font-weight: 600; color: {INK_PRIMARY}; margin: 0.2rem 0 0.9rem 0; }}
.bar-track {{ background: #1a1f28; border-radius: 6px; height: 10px; width: 100%; overflow: hidden; }}
.bar-fill {{ height: 10px; border-radius: 6px; }}
.bar-row {{ display:flex; justify-content: space-between; align-items:center;
            font-size:0.85rem; color:{INK_SECONDARY}; margin-bottom:2px; }}
.gap-box {{ border: 1px solid {ORANGE}55; background: {ORANGE}14; border-radius: 8px;
            padding: 0.8rem 1rem; margin: 0.9rem 0; display:flex; gap:0.9rem; align-items:center; }}
.gap-num {{ font-size: 1.6rem; font-weight: 700; color: {ORANGE}; white-space: nowrap; }}
.legend-grad {{ height: 8px; border-radius: 4px; background: linear-gradient(90deg, #1a1f28, {TEAL}); }}
</style>
""", unsafe_allow_html=True)

adoption, speed, sizes = load_data()

g_client = adoption[(adoption.location == "global") & (adoption.side == "client")].sort_values("date")
g_origin = adoption[(adoption.location == "global") & (adoption.side == "origin")].sort_values("date")
latest_client = g_client.iloc[-1]
latest_origin = g_origin.iloc[-1]
year_ago_client = g_client.iloc[0]
year_ago_origin_idx = (g_origin.date - (g_origin.date.max() - pd.Timedelta(days=364))).abs().idxmin()
year_ago_origin = g_origin.loc[year_ago_origin_idx]

client_latest_by_loc = (
    adoption[(adoption.side == "client") & (adoption.location != "global") & (adoption.date == latest_client.date)]
    .sort_values("share_pct", ascending=False)
)
leader, laggard = client_latest_by_loc.iloc[0], client_latest_by_loc.iloc[-1]
gap_pts = latest_client.share_pct - latest_origin.share_pct
days_to_deadline = (CNSA2_DEADLINE - date.today()).days

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
h_left, h_right = st.columns([3, 1])
with h_left:
    st.markdown("<div class='eyebrow'>🔐 PQC Readiness Monitor</div>", unsafe_allow_html=True)
    st.markdown("## Post-Quantum Migration Readiness")
    st.markdown(
        f"<div style='color:{INK_SECONDARY}'>Clients are <b style='color:{INK_PRIMARY}'>"
        f"~{latest_client.share_pct:.0f}%</b> ready. Servers are <b style='color:{INK_PRIMARY}'>"
        f"~{latest_origin.share_pct:.0f}%</b> ready. <span style='color:{ORANGE}'>The gap is the "
        f"risk</span> — data encrypted today is being harvested for decryption once quantum "
        f"computers arrive.</div>",
        unsafe_allow_html=True,
    )
with h_right:
    st.markdown("<div class='eyebrow' style='text-align:right'>Date range</div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(
            f"<div style='text-align:center'>{g_client.date.min():%b %Y} – "
            f"{g_client.date.max():%b %Y} ({len(g_client)}w)</div>",
            unsafe_allow_html=True,
        )

st.write("")

# ---------------------------------------------------------------------------
# KPI row
# ---------------------------------------------------------------------------
def kpi(col, label, value, caption, color=INK_PRIMARY):
    with col, st.container(border=True):
        st.markdown(f"<div class='eyebrow'>{label}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='kpi-value' style='color:{color}'>{value}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='kpi-caption'>{caption}</div>", unsafe_allow_html=True)


k1, k2, k3, k4 = st.columns(4)
kpi(k1, "HTTPS traffic, PQ-encrypted", f"{latest_client.share_pct:.0f}%",
    f"up from {year_ago_client.share_pct:.0f}% in {year_ago_client.date:%b %Y}", TEAL)
kpi(k2, "Origin servers, PQ key exchange", f"{latest_origin.share_pct:.0f}%",
    f"up from {year_ago_origin.share_pct:.0f}% in {year_ago_origin.date:%b %Y}", TEAL)
kpi(k3, "Days to CNSA 2.0 deadline", f"{days_to_deadline:,}",
    f"{CNSA2_DEADLINE:%b %Y} · signing & networking, NSS")
kpi(k4, "NIST-standardized PQ algorithms", f"{NIST_PQ_ALGO_COUNT}",
    "ML-KEM, ML-DSA, SLH-DSA — Aug 2024")

st.write("")

# ---------------------------------------------------------------------------
# Row A — trend + gap
# ---------------------------------------------------------------------------
row_a1, row_a2 = st.columns([2, 1])

with row_a1, st.container(border=True):
    st.markdown("<div class='eyebrow'>Client-side PQ encryption share</div>", unsafe_allow_html=True)
    trend_word = "more than doubled" if latest_client.share_pct > year_ago_client.share_pct * 1.8 else "climbed"
    st.markdown(
        f"<div class='headline'>Global PQ traffic {trend_word} to {latest_client.share_pct:.0f}%</div>",
        unsafe_allow_html=True,
    )
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=g_client.date, y=g_client.share_pct, mode="lines", line=dict(color=TEAL, width=2),
        fill="tozeroy", fillcolor="rgba(45, 217, 168, 0.13)", showlegend=False,
    ))
    marker_idx = [0, len(g_client) // 2, len(g_client) - 1]
    for i in marker_idx:
        fig.add_shape(type="line", x0=g_client.date.iloc[i], x1=g_client.date.iloc[i],
                      y0=0, y1=g_client.share_pct.iloc[i],
                      line=dict(color=ORANGE, width=1, dash="dot"))
    fig.add_trace(go.Scatter(
        x=g_client.date.iloc[marker_idx], y=g_client.share_pct.iloc[marker_idx],
        mode="markers", marker=dict(color=ORANGE, size=7), showlegend=False,
    ))
    fig.update_yaxes(title=None, ticksuffix="%")
    fig.update_xaxes(title=None)
    st.plotly_chart(style(fig, height=360, hovermode="x"), width="stretch")

with row_a2, st.container(border=True):
    st.markdown("<div class='eyebrow'>Client vs. server readiness</div>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='headline'>A {gap_pts:.0f}-point gap leaves most PQ handshakes "
        f"without a willing server</div>", unsafe_allow_html=True,
    )
    st.markdown(
        f"<div class='bar-row'><span>Clients (TLS handshakes)</span>"
        f"<span style='color:{INK_PRIMARY}'>{latest_client.share_pct:.0f}%</span></div>"
        f"<div class='bar-track'><div class='bar-fill' style='width:{latest_client.share_pct:.0f}%;"
        f"background:{TEAL}'></div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div class='bar-row' style='margin-top:0.8rem'><span>Origin servers (key exchange)</span>"
        f"<span style='color:{INK_PRIMARY}'>{latest_origin.share_pct:.0f}%</span></div>"
        f"<div class='bar-track'><div class='bar-fill' style='width:{latest_origin.share_pct:.0f}%;"
        f"background:{INK_MUTED}'></div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div class='gap-box'><div class='gap-num'>-{gap_pts:.0f}pt</div>"
        f"<div style='color:{INK_SECONDARY}; font-size:0.85rem'>gap between clients that ask "
        f"for PQ and servers that can answer</div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div style='color:{INK_MUTED}; font-size:0.82rem'>A ready client falls back to "
        f"classical crypto whenever the origin doesn't support PQ key exchange — every one "
        f"of those handshakes stays exposed to harvest-now-decrypt-later capture.</div>",
        unsafe_allow_html=True,
    )

st.write("")

# ---------------------------------------------------------------------------
# Row B — algorithm size trade-off + adoption by country
# ---------------------------------------------------------------------------
row_b1, row_b2 = st.columns(2)

with row_b1, st.container(border=True):
    st.markdown("<div class='eyebrow'>Algorithm trade-offs</div>", unsafe_allow_html=True)
    st.markdown("<div class='headline'>PQ signatures cost size, not speed</div>", unsafe_allow_html=True)
    classical = {"RSA-2048", "ECDSA-P256"}
    order = ["RSA-2048", "ECDSA-P256", "ML-KEM-768", "ML-DSA-65", "Falcon-512", "SPHINCS+-128s"]
    sz = sizes.set_index("algorithm").loc[order].reset_index()
    sz["is_classical"] = sz.algorithm.isin(classical)
    fig8 = go.Figure()
    for is_classical, label, color in [(True, "Classical (RSA / ECC)", GRAY_CLASSICAL),
                                        (False, "Post-quantum", TEAL)]:
        d = sz[sz.is_classical == is_classical]
        fig8.add_trace(go.Scatter(
            x=d.ciphertext_or_signature_bytes, y=d.algorithm, mode="markers", name=label,
            marker=dict(size=14, color=color, line=dict(width=1, color=CARD_BG)),
            hovertemplate="%{y}: %{x:,.0f} bytes<extra></extra>",
        ))
    fig8.update_xaxes(title="Key / signature size (bytes, log scale)", type="log")
    fig8.update_yaxes(title=None)
    st.plotly_chart(style(fig8, height=360, hovermode="closest"), width="stretch")

with row_b2, st.container(border=True):
    st.markdown("<div class='eyebrow'>Adoption by country</div>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='headline'>{leader.location} leads at {leader.share_pct:.0f}%; "
        f"{laggard.location} lags at {laggard.share_pct:.0f}%</div>", unsafe_allow_html=True,
    )
    m = client_latest_by_loc.copy()
    m["lat"] = m.location.map(lambda x: LOCATION_LATLON[x][0])
    m["lon"] = m.location.map(lambda x: LOCATION_LATLON[x][1])
    fig9 = go.Figure(go.Scattergeo(
        lat=m.lat, lon=m.lon, text=m.location,
        mode="markers+text", textposition="top center",
        textfont=dict(color=INK_PRIMARY, size=11),
        marker=dict(
            size=m.share_pct / 2.2, color=m.share_pct,
            colorscale=[[0, "#1a1f28"], [1, TEAL]],
            cmin=m.share_pct.min() - 5, cmax=m.share_pct.max(), line=dict(width=1, color=TEAL),
            showscale=False,
        ),
        hovertemplate="%{text}: %{marker.color:.1f}%<extra></extra>",
    ))
    fig9.update_geos(
        projection_type="natural earth", bgcolor=CARD_BG, showland=True, landcolor="#161b22",
        showcountries=True, countrycolor="#1e242e", showcoastlines=False, showocean=False,
        showframe=False,
    )
    fig9.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=10), paper_bgcolor=CARD_BG, font=FONT)
    st.plotly_chart(fig9, width="stretch")
    st.markdown(
        f"<div style='display:flex; justify-content:space-between; font-size:0.75rem; "
        f"color:{INK_MUTED}'><span>Lower</span><span>Higher</span></div>"
        f"<div class='legend-grad'></div>",
        unsafe_allow_html=True,
    )

st.divider()

# ---------------------------------------------------------------------------
# Full detail (deeper interaction, kept from the original build)
# ---------------------------------------------------------------------------
tab_adoption, tab_tradeoffs = st.tabs(["📈 Full adoption detail", "⚖️ Full algorithm detail"])

with tab_adoption:
    st.subheader("Client-side adoption by region")
    default_locs = ["US", "DE", "JP"]
    picked = st.multiselect("Regions to compare (max 9)", LOCATIONS, default=default_locs,
                             max_selections=9)
    show_global = st.checkbox("Show global average (dashed reference)", value=True)

    fig2 = go.Figure()
    for loc in picked:
        d = adoption[(adoption.location == loc) & (adoption.side == "client")].sort_values("date")
        fig2.add_trace(go.Scatter(x=d.date, y=d.share_pct, name=loc, mode="lines",
                                   line=dict(color=LOCATION_COLOR[loc], width=2)))
    if show_global:
        fig2.add_trace(go.Scatter(x=g_client.date, y=g_client.share_pct, name="global",
                                   mode="lines", line=dict(color=INK_MUTED, width=2, dash="dash")))
    fig2.update_yaxes(title="Client-side PQ share (%)", ticksuffix="%")
    if picked or show_global:
        st.plotly_chart(style(fig2), width="stretch")
    else:
        st.info("Pick at least one region above.")

    st.subheader(f"Latest snapshot by region — {latest_client.date:%Y-%m-%d}")
    snap = client_latest_by_loc.sort_values("share_pct")
    lo, hi = snap.share_pct.min(), snap.share_pct.max()
    fig3 = go.Figure(go.Bar(
        x=snap.share_pct, y=snap.location, orientation="h",
        marker=dict(color=snap.share_pct, colorscale=[[0, "#1a1f28"], [1, TEAL]], cmin=lo, cmax=hi),
        text=[f"{v:.1f}%" for v in snap.share_pct], textposition="outside",
        hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
    ))
    fig3.update_xaxes(title="Client-side PQ share (%)", ticksuffix="%")
    fig3.update_yaxes(title=None)
    st.plotly_chart(style(fig3, height=340, hovermode="closest"), width="stretch")
    with st.expander("Table view"):
        st.dataframe(client_latest_by_loc[["location", "share_pct"]], width="stretch", hide_index=True)

with tab_tradeoffs:
    st.subheader("Speed vs. size: what PQ algorithms cost on the hot path")
    st.caption(
        "Each point is one PQ algorithm's typical hot-path operation (key "
        "encapsulation for the KEM, signing for the signature schemes). "
        "Classical RSA-2048 / ECDSA-P256 have no comparable liboqs benchmark in "
        "this dataset, so they appear only in the size comparison above."
    )
    primary_op = {"ML-KEM-768": "encaps", "ML-DSA-65": "sign", "Falcon-512": "sign", "SPHINCS+-128s": "sign"}
    speed_primary = speed[speed.apply(lambda r: r["operation"] == primary_op.get(r["algorithm"]), axis=1)]
    merged = speed_primary.merge(
        sizes[["algorithm", "type", "ciphertext_or_signature_bytes"]], on="algorithm"
    )
    fig4 = go.Figure()
    for _, row in merged.iterrows():
        op_label = "encaps" if row.algorithm == "ML-KEM-768" else "sign"
        fig4.add_trace(go.Scatter(
            x=[row.ops_per_sec], y=[row.ciphertext_or_signature_bytes],
            mode="markers+text", name=row.algorithm,
            marker=dict(size=16, color=ALGO_COLOR[row.algorithm], line=dict(width=2, color=CARD_BG)),
            text=[row.algorithm], textposition="top center",
            textfont=dict(color=INK_PRIMARY, size=12),
            hovertemplate=(f"<b>{row.algorithm}</b><br>{op_label}: "
                           "%{x:,.0f} ops/sec<br>output: %{y:,.0f} bytes<extra></extra>"),
        ))
    fig4.update_xaxes(title="Operations / sec (log scale, est. @ 3.0 GHz)", type="log")
    fig4.update_yaxes(title="Ciphertext / signature size (bytes, log scale)", type="log")
    fig4.update_layout(showlegend=False)
    st.plotly_chart(style(fig4, height=420, hovermode="closest"), width="stretch")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Signature algorithms — operations per second**")
        sig = speed[speed.type == "signature"]
        fig5 = go.Figure()
        for op in ["keygen", "sign", "verify"]:
            d = sig[sig.operation == op]
            fig5.add_trace(go.Bar(x=d.algorithm, y=d.ops_per_sec, name=op,
                                   marker_color=OPERATION_COLOR[op],
                                   text=[compact(v) for v in d.ops_per_sec], textposition="outside"))
        fig5.update_yaxes(title="ops/sec (log)", type="log")
        fig5.update_layout(barmode="group")
        st.plotly_chart(style(fig5, height=380, hovermode="closest"), width="stretch")
    with col_b:
        st.markdown("**ML-KEM-768 — operations per second**")
        kem = speed[speed.algorithm == "ML-KEM-768"]
        fig6 = go.Figure(go.Bar(
            x=kem.operation, y=kem.ops_per_sec, marker_color=TEAL,
            text=[compact(v) for v in kem.ops_per_sec], textposition="outside",
        ))
        fig6.update_yaxes(title="ops/sec")
        st.plotly_chart(style(fig6, height=380, hovermode="closest"), width="stretch")

    st.subheader("Key & signature/ciphertext sizes: PQ vs. classical")
    st.caption(
        "Public keys and signatures/ciphertexts for PQ algorithms run larger "
        "than their classical counterparts — SPHINCS+-128s in particular trades "
        "a tiny 32-byte public key for a 7.9 KB signature. Values marked "
        "**TODO-verify** below are hand-transcribed from the cited standards "
        "and not yet independently re-checked (see source column)."
    )
    fig7 = go.Figure()
    fig7.add_trace(go.Bar(y=sz.algorithm, x=sz.public_key_bytes, name="Public key", orientation="h",
                           marker_color=CAT_BLUE, text=[compact(v) for v in sz.public_key_bytes],
                           textposition="outside"))
    fig7.add_trace(go.Bar(y=sz.algorithm, x=sz.ciphertext_or_signature_bytes, name="Ciphertext / signature",
                           orientation="h", marker_color=TEAL,
                           text=[compact(v) for v in sz.ciphertext_or_signature_bytes], textposition="outside"))
    fig7.update_xaxes(title="Bytes (log scale)", type="log")
    fig7.update_layout(barmode="group")
    st.plotly_chart(style(fig7, height=380, hovermode="closest"), width="stretch")
    with st.expander("Table view & sources"):
        st.dataframe(sizes, width="stretch", hide_index=True)

st.divider()
st.caption(
    "Data: Cloudflare Radar (client/origin adoption, CC BY-NC 4.0) · "
    "Open Quantum Safe liboqs continuous benchmarking (algorithm speed, MIT) · "
    "NIST FIPS 203/204/205 and RFC 8017 / FIPS 186-5 (algorithm sizes) · "
    "NSA CNSA 2.0 timeline (deadline KPI). "
    "No live network calls — all figures are frozen in data/processed/. "
    "Full provenance and caveats: data/README.md."
)
