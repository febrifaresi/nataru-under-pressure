"""Nataru Under Pressure: Streamlit dashboard.

Run locally:   streamlit run dashboard/app.py
Data:          dashboard/data/ (exported by src/export_dashboard_data.py)
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).parent / "data"
REPO_URL = "https://github.com/febrifaresi/nataru-under-pressure"
NOTEBOOKS_URL = REPO_URL + "/tree/main/notebooks"
DECK_URL = REPO_URL + "/blob/main/deck/Nataru%20Under%20Pressure.pdf"

INK, INK2, MUTED, GRID, LINE = "#14213D", "#4A5568", "#6B7686", "#E8EDF3", "#DCE3EC"
BLUE, BLUE_LIGHT, ORANGE, GREEN, NEUTRAL = "#257DE0", "#A9CBF2", "#F47230", "#00B894", "#9AA4B2"
FONT = "Inter, -apple-system, Segoe UI, Arial, sans-serif"

st.set_page_config(page_title="Nataru Under Pressure", page_icon="🎄", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, p, li, label, input, button, [data-testid="stWidgetLabel"] { font-family: Inter, -apple-system, "Segoe UI", Arial, sans-serif !important; }
.stApp { background: #F5F7FA; }
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"], .block-container { padding-top: 1.2rem; padding-bottom: 3rem; max-width: 1440px; }
footer { visibility: hidden; }
.hero { background: linear-gradient(120deg, #14213D 0%, #1B2F57 100%); border-radius: 18px; padding: 34px 40px 30px; margin-bottom: 18px; position: relative; overflow: hidden; }
.hero:before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 6px; background: #F47230; }
.hero .eyebrow { color: #F6A06B; font-size: 12px; font-weight: 600; letter-spacing: .12em; text-transform: uppercase; margin: 0 0 10px; }
.hero h1 { font-family: "Space Grotesk", Inter, sans-serif !important; color: #FBFBF8; font-size: 40px; font-weight: 600; line-height: 1.1; margin: 0 0 10px; padding: 0; }
.hero .sub { color: #BFCCE0; font-size: 16px; line-height: 1.55; max-width: 1000px; margin: 0 0 18px; }
.hero .links a { display: inline-block; color: #FBFBF8 !important; text-decoration: none; font-size: 13px; font-weight: 600; border: 1px solid #3A4E78; border-radius: 999px; padding: 6px 14px; margin: 0 8px 6px 0; }
.hero-kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 22px; }
.hk { background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.10); border-radius: 12px; padding: 14px 16px; }
.hk .l { color: #9FB0CC; font-size: 12px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }
.hk .v { font-family: "Space Grotesk", Inter, sans-serif; color: #FBFBF8; font-size: 30px; font-weight: 600; line-height: 1.15; margin-top: 4px; }
.hk .n { color: #BFCCE0; font-size: 13px; margin-top: 2px; }
.stTabs [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid #DCE3EC; }
.stTabs [data-baseweb="tab"] { height: 44px; padding: 0 18px; }
.stTabs [data-baseweb="tab"] p { font-size: 15px; font-weight: 600; }
.stTabs [data-baseweb="tab-highlight"] { background-color: #257DE0; height: 3px; }
[data-testid="stVerticalBlockBorderWrapper"] { background: #FFFFFF; border-color: #E2E8F0 !important; border-radius: 14px !important; }
.kpis { display: grid; gap: 12px; margin: 4px 0 14px; }
.kpi { background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; padding: 16px 18px; }
.kpi .l { color: #6B7686; font-size: 12px; font-weight: 600; letter-spacing: .06em; text-transform: uppercase; }
.kpi .v { font-family: "Space Grotesk", Inter, sans-serif; color: #14213D; font-size: 30px; font-weight: 600; line-height: 1.15; margin-top: 4px; }
.kpi .n { color: #4A5568; font-size: 13px; margin-top: 4px; line-height: 1.4; }
.kpi.up { border-left: 4px solid #257DE0; } .kpi.down { border-left: 4px solid #F47230; }
.sec { font-family: "Space Grotesk", Inter, sans-serif; color: #14213D; font-size: 18px; font-weight: 600; margin: 2px 0 2px; }
.secsub { color: #6B7686; font-size: 13px; margin: 0 0 8px; }
.note { color: #6B7686; font-size: 12.5px; line-height: 1.5; }
.mcard { background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; padding: 18px 20px; margin-bottom: 12px; }
.mcard h4 { font-family: "Space Grotesk", Inter, sans-serif; color: #14213D; font-size: 16px; margin: 0 0 6px; }
.mcard p { color: #4A5568; font-size: 14px; line-height: 1.55; margin: 0; }
.foot { color: #6B7686; font-size: 12px; text-align: center; margin-top: 28px; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load():
    t = {p.stem: pd.read_parquet(p) for p in DATA.glob("*.parquet")}
    for k in ("nataru_summary", "forecast_meta"):
        t[k] = json.loads((DATA / f"{k}.json").read_text(encoding="utf-8"))
    t["panel"]["period"] = pd.to_datetime(t["panel"]["period"])
    t["mode_share"]["period"] = pd.to_datetime(t["mode_share"]["period"])
    return t


T = load()
S = T["nataru_summary"]
NM = T["nataru_by_mode"]
HH = T["household_finances"]
FC = T["forecast_frozen"]
BASE_SCEN = "Jobs index holds at Nov 2026 level"
FRIENDLY = {"id_dom_dep_total": "Domestic flights", "id_rail_longdist_java": "Intercity rail, Java",
            "id_rail_outside_java": "Rail, Sumatra & Sulawesi", "id_sea_dep_5ports": "Inter-island ships",
            "id_trips_domestic": "Domestic tourist trips (all modes)", "id_hotel_occ": "Star-hotel occupancy",
            "id_intl_dep_total": "International departures", "sg_visitors_air_id": "Indonesians flying to Singapore",
            "sg_outbound_air": "Singaporeans flying abroad", "sg_changi_pax": "Changi passengers"}
FC["label"] = FC["series_id"].map(FRIENDLY).fillna(FC["label"])


def layout(fig, height=360, legend=True):
    fig.update_layout(template="plotly_white", height=height, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                      margin=dict(l=8, r=8, t=12, b=8), font=dict(color=INK2, size=12, family=FONT), showlegend=legend,
                      legend=dict(orientation="h", y=-0.2, x=0), hoverlabel=dict(bgcolor="white", font=dict(family=FONT)))
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=LINE, tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=LINE, tickfont=dict(color=MUTED))
    return fig


def section(title, sub=None):
    st.markdown(f"<div class='sec'>{title}</div>" + (f"<div class='secsub'>{sub}</div>" if sub else ""), unsafe_allow_html=True)


def chart(fig, title=None, sub=None, height=360, legend=True):
    if title:
        section(title, sub)
    st.plotly_chart(layout(fig, height, legend), width="stretch", config={"displayModeBar": False})


def kpis(items):
    html = "".join(f"<div class='kpi {it.get('tone', '')}'><div class='l'>{it['l']}</div><div class='v'>{it['v']}</div>"
                   f"<div class='n'>{it.get('n', '')}</div></div>" for it in items)
    st.markdown(f"<div class='kpis' style='grid-template-columns:repeat({len(items)},1fr)'>{html}</div>", unsafe_allow_html=True)


def pct(x):
    return f"{x*100:+.0f}%"


d25 = NM[NM.y == 2025].set_index("series_id")
share = {int(k): v for k, v in S["air_share_december"].items()}
f_dec = FC[(FC.period == "2026-12-01") & (FC.scenario == BASE_SCEN)].set_index("series_id")

# ------------------------------------------------------------------ hero
st.markdown(f"""
<div class="hero">
  <div class="eyebrow">Southeast Asia · Christmas & New Year travel · all transport modes</div>
  <h1>Nataru Under Pressure</h1>
  <p class="sub">Does a weaker economy stop people travelling at Natal dan Tahun Baru, or do they travel differently?
  Monthly data from BPS, Bank Indonesia and SingStat, 2017 to the latest release, plus a forecast for Nataru 2026/27
  frozen before any of its data exist.</p>
  <div class="links"><a href="{REPO_URL}" target="_blank">GitHub repository</a><a href="{NOTEBOOKS_URL}" target="_blank">Notebooks</a><a href="{DECK_URL}" target="_blank">Deck (PDF)</a></div>
  <div class="hero-kpis">
    <div class="hk"><div class="l">Domestic flights, Dec 2025</div><div class="v">{pct(d25.loc['id_dom_dep_total','dec_yoy'])}</div><div class="n">vs December 2024</div></div>
    <div class="hk"><div class="l">Intercity rail Java, Dec 2025</div><div class="v">{pct(d25.loc['id_rail_longdist_java','dec_yoy'])}</div><div class="n">ships {pct(d25.loc['id_sea_dep_5ports','dec_yoy'])}, all trips {pct(d25.loc['id_trips_domestic','dec_yoy'])}</div></div>
    <div class="hk"><div class="l">Air share of Nataru trips</div><div class="v">{share[2025]*100:.0f}%</div><div class="n">down from {share[2018]*100:.0f}% in December 2018</div></div>
    <div class="hk"><div class="l">Lower-income confidence</div><div class="v">{HH[HH.y==2026].id_cci_low.iloc[0]:.0f}</div><div class="n">Sep-Nov 2026, lowest since 2020 (top group {HH[HH.y==2026].id_cci_high.iloc[0]:.0f})</div></div>
  </div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Nataru by mode", "Households", "Forecast 2026/27", "Monthly explorer", "Method"])

# ------------------------------------------------------------------ by mode
with tab1:
    seasons = {2025: "Nataru 2025 (Dec 2025)", 2024: "Nataru 2024", 2023: "Nataru 2023", 2019: "Nataru 2019", 2018: "Nataru 2018"}
    season = st.segmented_control("Season", list(seasons), default=2025, format_func=lambda y: seasons[y]) or 2025
    order = ["id_dom_dep_total", "id_rail_longdist_java", "id_rail_outside_java", "id_sea_dep_5ports", "id_trips_domestic",
             "id_hotel_occ", "id_outbound_air", "id_rail_commuter_jkt", "sg_visitors_air_id", "sg_outbound_air"]
    d = NM[(NM.y == season) & NM.series_id.isin(order)].set_index("series_id").reindex(order).dropna(subset=["dec_yoy"])
    l, r = st.columns([1.35, 1], gap="medium")
    with l:
        with st.container(border=True):
            dd = d.iloc[::-1]
            fig = go.Figure(go.Bar(x=dd.dec_yoy * 100, y=dd["mode"], orientation="h",
                                   marker_color=[BLUE if v >= 0 else ORANGE for v in dd.dec_yoy],
                                   text=[pct(v) for v in dd.dec_yoy], textposition="outside", cliponaxis=False,
                                   hovertemplate="%{y}: %{x:+.1f}%<extra></extra>"))
            fig.add_vline(x=0, line=dict(color=INK2, width=1))
            lo, hi = dd.dec_yoy.min() * 100, dd.dec_yoy.max() * 100
            fig.update_xaxes(title="December vs December a year earlier, %", range=[min(lo, 0) - 8, max(hi, 0) + 8])
            chart(fig, f"December {season}: change by mode", "Average daily volume; hotels = occupancy rate", 430, legend=False)
    with r:
        with st.container(border=True):
            dd = d.iloc[::-1]
            fig = go.Figure()
            fig.add_bar(x=dd.son_yoy * 100, y=dd["mode"], orientation="h", name="Sep-Nov (ordinary months)", marker_color=NEUTRAL)
            fig.add_bar(x=dd.dec_yoy * 100, y=dd["mode"], orientation="h", name="December (Nataru)", marker_color=BLUE)
            fig.update_layout(barmode="group", bargap=0.25)
            fig.update_xaxes(title="Year-on-year, %")
            chart(fig, "Holiday month vs ordinary months", "Did December do better or worse than the months before it?", 430)
    with st.container(border=True):
        ms = T["mode_share"]
        dec = ms[(ms.period.dt.month == 12) & ~ms.period.dt.year.isin([2020, 2021])]
        fig = go.Figure(go.Scatter(x=dec.period.dt.year.astype(str), y=dec.air_share * 100, mode="lines+markers+text",
                                   text=[f"{v*100:.0f}%" for v in dec.air_share], textposition="top center",
                                   line=dict(color=ORANGE, width=3), marker=dict(size=8)))
        fig.update_yaxes(title="Air share, %", range=[25, 60]); fig.update_xaxes(type="category")
        chart(fig, "Flying's share of intercity Nataru trips", "December: flights / (flights + intercity rail + inter-island ships); 2020-21 left out", 300, legend=False)

# ------------------------------------------------------------------ households
with tab2:
    h = HH[HH.y >= 2015]
    h26, h25 = HH[HH.y == 2026].iloc[0], HH[HH.y == 2025].iloc[0]
    kpis([
        {"l": "Confidence, all households", "v": f"{h26.id_cci:.0f}", "n": f"Sep-Nov 2026 · {h26.id_cci - h25.id_cci:+.1f} vs 2025"},
        {"l": "Spending Rp1-2m / month", "v": f"{h26.id_cci_low:.0f}", "n": f"{h26.id_cci_low - h25.id_cci_low:+.1f} vs 2025 · lowest since 2020", "tone": "down"},
        {"l": "Spending > Rp5m / month", "v": f"{h26.id_cci_high:.0f}", "n": f"{h26.id_cci_high - h25.id_cci_high:+.1f} vs 2025", "tone": "up"},
        {"l": "Share of income saved", "v": f"{h26.id_saving_share:.1f}%", "n": "about 19-20% before COVID"},
    ])
    l, r = st.columns(2, gap="medium")
    with l:
        with st.container(border=True):
            fig = go.Figure()
            names = {"id_cci_low": ("Rp1-2m", ORANGE), "id_cci_lowmid": ("Rp2.1-3m", "#F6A06B"), "id_cci_mid": ("Rp3.1-4m", NEUTRAL),
                     "id_cci_uppermid": ("Rp4.1-5m", BLUE_LIGHT), "id_cci_high": (">Rp5m", BLUE)}
            for c, (n, col) in names.items():
                fig.add_scatter(x=h.y, y=h[c], name=n, mode="lines+markers", line=dict(color=col, width=2.5))
            fig.add_hline(y=100, line=dict(color=INK2, dash="dash", width=1))
            fig.update_yaxes(title="Consumer confidence index (100 = neutral)")
            chart(fig, "Confidence by monthly household spending", "Bank Indonesia Consumer Survey, Sep-Nov average", 380)
    with r:
        with st.container(border=True):
            fig = go.Figure()
            fig.add_scatter(x=h.y, y=h.id_cci_jobs_now, name="Job availability", mode="lines+markers", line=dict(color=BLUE, width=2.5))
            fig.add_scatter(x=h.y, y=h.id_cci_income_now, name="Current income", mode="lines+markers", line=dict(color=GREEN, width=2.5))
            fig.add_hline(y=100, line=dict(color=INK2, dash="dash", width=1))
            fig.update_yaxes(title="Index (100 = neutral)")
            chart(fig, "Jobs and income, as households see them", "Sep-Nov average", 380)

# ------------------------------------------------------------------ forecast
with tab3:
    meta = T["forecast_meta"]
    st.markdown(f"<div class='note' style='margin-bottom:8px'>Frozen on <b>{meta['made_on']}</b> from data up to {meta['origin']} "
                f"(Bank Indonesia job index to {meta['jobs_index_last']['period'][:7]}). December 2026 actuals arrive in early February 2027.</div>",
                unsafe_allow_html=True)
    scen = st.segmented_control("Job-market scenario for January", list(FC.scenario.unique()), default=BASE_SCEN) or BASE_SCEN
    month = st.segmented_control("Month", ["2026-12-01", "2027-01-01", "2026-11-01"], default="2026-12-01",
                                 format_func=lambda m: {"2026-11-01": "Nov 2026", "2026-12-01": "Dec 2026 (Nataru peak)", "2027-01-01": "Jan 2027"}[m]) or "2026-12-01"
    f = FC[(FC.scenario == scen) & (FC.period == month)].copy()
    f["lo"] = f.lo80 / f.same_month_last_year - 1; f["hi"] = f.hi80 / f.same_month_last_year - 1
    f = f.sort_values("yoy_forecast")
    l, r = st.columns([1.35, 1], gap="medium")
    with l:
        with st.container(border=True):
            fig = go.Figure()
            for _, row in f.iterrows():
                c = NEUTRAL if row.method != "model" else (ORANGE if row.yoy_forecast < 0 else BLUE)
                fig.add_scatter(x=[row.lo * 100, row.hi * 100], y=[row.label, row.label], mode="lines",
                                line=dict(color=c, width=10), opacity=0.25, showlegend=False, hoverinfo="skip")
                fig.add_scatter(x=[row.yoy_forecast * 100], y=[row.label], mode="markers", marker=dict(color=c, size=12),
                                showlegend=False, hovertemplate=f"{row.label}: %{{x:+.1f}}% (80%: {row.lo*100:+.0f}% to {row.hi*100:+.0f}%)<extra></extra>")
            fig.add_vline(x=0, line=dict(color=INK2, width=1))
            fig.update_xaxes(title="vs same month a year earlier, %")
            chart(fig, "Forecast by series", "Dot = forecast, band = 80% interval; grey = last year's level forecasts best for this series", 460, legend=False)
    with r:
        with st.container(border=True):
            section("Forecast table")
            show = pd.DataFrame({"Series": f.label, "Forecast": f.forecast.map("{:,.0f}".format),
                                 "vs last year": f.yoy_forecast.map(pct),
                                 "80% interval": [f"{a*100:+.0f}% to {b*100:+.0f}%" for a, b in zip(f.lo, f.hi)],
                                 "Method": f.method.map({"model": "model", "seasonal_naive": "last year's level"})})
            st.dataframe(show.iloc[::-1], hide_index=True, width="stretch")
            st.markdown("<div class='note'>Hotels are an occupancy rate (%), not a count. The method rule (model only where it beat "
                        "last year's level in the backtest) was fixed before the forecast was produced.</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ explorer
with tab4:
    p = T["panel"]
    labels = p[["series_id", "label", "group"]].drop_duplicates().sort_values(["group", "label"])
    demand = labels[~labels.series_id.str.startswith(("id_cci", "id_saving"))]
    default = [x for x in ["id_dom_dep_total", "id_rail_longdist_java", "id_sea_dep_5ports"] if x in set(demand.series_id)]
    pick = st.multiselect("Series", demand.series_id.tolist(), default=default,
                          format_func=lambda s: demand.set_index("series_id").label[s])
    view = st.segmented_control("View", ["Year-on-year change", "Monthly level"], default="Year-on-year change") or "Year-on-year change"
    with st.container(border=True):
        fig = go.Figure()
        cols = [ORANGE, BLUE, GREEN, "#F2A600", "#EE7FAC", NEUTRAL]
        for i, sid in enumerate(pick):
            s = p[p.series_id == sid].set_index("period")["value"].sort_index()
            y = (s / s.shift(12) - 1) * 100 if view.startswith("Year") else s
            if view.startswith("Year"):
                y = y.loc["2023-01":]
            fig.add_scatter(x=y.index, y=y, name=demand.set_index("series_id").label[sid], mode="lines",
                            line=dict(color=cols[i % len(cols)], width=2.5))
        if view.startswith("Year"):
            fig.add_hline(y=0, line=dict(color=INK2, width=1))
        for yy in range(2017, 2027):
            fig.add_vrect(x0=f"{yy}-12-01", x1=f"{yy}-12-31", fillcolor="#FDE7D9", opacity=0.6, line_width=0, layer="below")
        fig.update_yaxes(title="% vs a year earlier" if view.startswith("Year") else "Monthly volume")
        chart(fig, view, "Shaded = December (Nataru)", 420)

# ------------------------------------------------------------------ method
with tab5:
    cards = [
        ("The question", "Does a weaker economy stop people in Southeast Asia from travelling at Christmas and New Year, or change how they travel? Every public mode is covered, not one airline."),
        ("Data", "BPS: air passengers by airport, rail by segment, inter-island ships, domestic tourist trips (all modes), hotel occupancy, trips abroad. Bank Indonesia Consumer Survey: confidence by spending group, jobs, income, savings. SingStat: Changi, Singaporeans' trips abroad, visitors by country."),
        ("Nataru measures", "December vs December a year earlier (average daily volume), the same for September-November as the 'ordinary' benchmark, the December peak vs September-November, and flying's share of intercity trips."),
        ("Forecast model", "Year-on-year growth per series with AR(1) errors: holidays that moved vs last year (Ramadan, Lebaran, Chinese New Year, Idul Adha) and the Bank Indonesia job-availability index. COVID comparisons are excluded."),
        ("Backtest and rule", "12 rolling origins, 1-5 months ahead, against 'same month last year'. Where the model did not win, the frozen forecast uses last year's level."),
        ("Limitations", "Associations, not causes: air travel is also shaped by fleet and fares. Domestic tourist trips changed method after 2019, so only recent changes are used. Ships cover 5 main ports; hotels are star hotels only."),
    ]
    l, r = st.columns(2, gap="medium")
    for i, (hd, tx) in enumerate(cards):
        (l if i % 2 == 0 else r).markdown(f"<div class='mcard'><h4>{hd}</h4><p>{tx}</p></div>", unsafe_allow_html=True)

st.markdown(f"<div class='foot'>Data: BPS-Statistics Indonesia, Bank Indonesia, SingStat (public). Built by Febri Faresi · "
            f"<a href='{REPO_URL}' target='_blank'>source code</a></div>", unsafe_allow_html=True)
