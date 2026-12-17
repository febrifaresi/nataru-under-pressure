"""Nataru Under Pressure: Streamlit dashboard.

Run locally:   streamlit run dashboard/app.py
Data:          dashboard/data/ (exported by src/export_dashboard_data.py)
Icons:         Material Icons (Apache License 2.0), inlined as SVG paths.
"""
import json
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).parent / "data"
REPO_URL = "https://github.com/febrifaresi/nataru-under-pressure"
NOTEBOOKS_URL = REPO_URL + "/tree/main/notebooks"
DECK_URL = REPO_URL + "/blob/main/deck/Nataru%20Under%20Pressure.pdf"

# Palette: warm paper, evergreen ink, festive coral and gold.
CREAM, PAPER = "#FFF8EF", "#FFFFFF"
INK, INK2, MUTED = "#1D2B28", "#4E5D58", "#7A8783"
LINE, GRID = "#EEE2D1", "#F4ECE1"
PINE, CORAL, GOLD, SKY, PLUM, SAND = "#1F7A63", "#E2553F", "#F0A830", "#3E8EC4", "#8E5A9B", "#C9B79C"
FONT = "'Plus Jakarta Sans', -apple-system, 'Segoe UI', Arial, sans-serif"

st.set_page_config(page_title="Nataru Under Pressure", page_icon="🎄", layout="wide")

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, p, li, label, input, button, textarea, [data-testid="stWidgetLabel"] {{ font-family: {FONT} !important; }}
.stApp {{ background: {CREAM}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stMainBlockContainer"], .block-container {{ padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1400px; }}
footer {{ visibility: hidden; }}
a {{ color: {PINE}; }}

/* ---------- boarding pass hero ---------- */
.pass {{ display: grid; grid-template-columns: 1fr 360px; background: {PAPER}; border-radius: 26px; overflow: hidden;
        box-shadow: 0 18px 40px -24px rgba(31,58,50,.35); border: 1px solid {LINE}; margin-bottom: 26px; }}
.pass-main {{ display: flex; flex-direction: column; }}
.pass-top {{ background: linear-gradient(115deg, #16423A 0%, #1F5A4C 100%); padding: 16px 34px; display: flex;
            justify-content: space-between; align-items: center; position: relative; }}
.pass-top .brand {{ color: #FDF6EA; font-size: 12px; font-weight: 700; letter-spacing: .18em; text-transform: uppercase; }}
.pass-top .brand b {{ color: {GOLD}; }}
.garland {{ display: flex; gap: 10px; }}
.garland i {{ width: 10px; height: 10px; border-radius: 50%; display: block; }}
.pass-body {{ padding: 26px 34px 28px; flex: 1; }}
.pass-body h1 {{ font-family: 'Fraunces', Georgia, serif !important; color: {INK}; font-size: 52px; font-weight: 600; line-height: 1.02;
                letter-spacing: -.01em; margin: 0 0 12px; padding: 0; }}
.pass-body h1 em {{ color: {CORAL}; font-style: italic; }}
.pass-body .q {{ color: {INK2}; font-size: 17px; line-height: 1.55; max-width: 760px; margin: 0 0 22px; }}
.route {{ display: flex; align-items: center; gap: 16px; margin: 0 0 22px; max-width: 760px; }}
.route .city {{ font-family: 'Fraunces', Georgia, serif; color: {INK}; font-size: 26px; font-weight: 600; line-height: 1; }}
.route .city small {{ display: block; font-family: {FONT}; color: {MUTED}; font-size: 11px; font-weight: 700; letter-spacing: .14em;
                     text-transform: uppercase; margin-bottom: 6px; }}
.route .path {{ flex: 1; border-top: 2px dashed {SAND}; position: relative; height: 0; }}
.route .path span {{ position: absolute; left: 50%; top: -14px; transform: translateX(-50%); background: {PAPER}; padding: 0 10px; line-height: 0; }}
.route .path svg {{ width: 28px; height: 28px; display: block; }}
.fields {{ display: grid; grid-template-columns: repeat(4, auto); gap: 8px 34px; justify-content: start; margin-bottom: 20px; }}
.fields .k {{ color: {MUTED}; font-size: 11px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; }}
.fields .v {{ color: {INK}; font-size: 15px; font-weight: 600; margin-top: 3px; }}
.btns a {{ display: inline-flex; align-items: center; gap: 6px; text-decoration: none !important; font-size: 13.5px; font-weight: 700;
          border-radius: 999px; padding: 9px 18px; margin: 0 8px 6px 0; }}
.btns a.pri {{ background: {CORAL}; color: #FFFFFF !important; }}
.btns a.sec {{ background: #FFF1E3; color: {INK} !important; border: 1px solid {LINE}; }}
.pass-stub {{ background: #FFF4E6; position: relative; padding: 30px 30px 26px; display: flex; flex-direction: column;
             border-left: 2px dashed #E8D5BC; }}
.pass-stub:before, .pass-stub:after {{ content: ""; position: absolute; left: -15px; width: 28px; height: 28px; border-radius: 50%; background: {CREAM}; }}
.pass-stub:before {{ top: -14px; }} .pass-stub:after {{ bottom: -14px; }}
.pass-stub .k {{ color: {CORAL}; font-size: 11px; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; }}
.pass-stub .ans {{ font-family: 'Fraunces', Georgia, serif; color: {INK}; font-size: 30px; font-weight: 600; line-height: 1.12; margin: 10px 0 18px; }}
.stubrow {{ display: flex; justify-content: space-between; padding: 9px 0; border-top: 1px solid #EBD9C2; font-size: 14px; color: {INK2}; }}
.stubrow b {{ font-weight: 700; }}
.barcode {{ margin-top: auto; padding-top: 18px; }}
.barcode div {{ height: 44px; background: repeating-linear-gradient(90deg, {INK} 0 2px, transparent 2px 4px, {INK} 4px 5px, transparent 5px 9px,
               {INK} 9px 12px, transparent 12px 14px); opacity: .85; border-radius: 2px; }}
.barcode span {{ display: block; color: {MUTED}; font-size: 11px; letter-spacing: .3em; margin-top: 6px; }}

/* ---------- itinerary tickets ---------- */
.h2 {{ font-family: 'Fraunces', Georgia, serif; color: {INK}; font-size: 26px; font-weight: 600; margin: 0 0 4px; }}
.h2sub {{ color: {MUTED}; font-size: 14px; margin: 0 0 14px; }}
.tickets {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 14px; margin-bottom: 30px; }}
.tk {{ background: {PAPER}; border: 1px solid {LINE}; border-radius: 20px; padding: 18px 18px 16px; position: relative; overflow: hidden; }}
.tk:after {{ content: ""; position: absolute; right: -18px; top: 50%; width: 30px; height: 30px; border-radius: 50%; background: {CREAM};
            border: 1px solid {LINE}; transform: translateY(-50%); }}
.tk .ic {{ width: 42px; height: 42px; border-radius: 14px; display: flex; align-items: center; justify-content: center; margin-bottom: 12px; }}
.tk .nm {{ color: {INK2}; font-size: 13.5px; font-weight: 600; min-height: 36px; line-height: 1.35; }}
.tk .big {{ font-family: 'Fraunces', Georgia, serif; font-size: 36px; font-weight: 600; line-height: 1.05; margin-top: 4px; }}
.tk .cap {{ color: {MUTED}; font-size: 12px; margin-top: 2px; }}
.tk .fc {{ margin-top: 12px; padding-top: 10px; border-top: 1px dashed {LINE}; color: {INK2}; font-size: 12.5px; }}
.tk .fc b {{ color: {INK}; }}

/* ---------- tabs as pill stops ---------- */
.stTabs [role="tablist"], .stTabs [data-baseweb="tab-list"] {{ gap: 10px; border: none !important; box-shadow: none !important; flex-wrap: wrap; margin-bottom: 10px; }}
.stTabs [role="tablist"] > :not([role="tab"]) {{ display: none !important; }}
.stTabs > div:first-child, .stTabs > div > div:first-child {{ border-bottom: none !important; box-shadow: none !important; }}
.stTabs [role="tab"] {{ height: 44px; padding: 0 20px !important; background: {PAPER} !important; border: 1px solid {LINE} !important;
                       border-radius: 999px !important; display: flex; align-items: center; }}
.stTabs [role="tab"] p {{ font-size: 14.5px; font-weight: 700; color: {INK2} !important; }}
.stTabs [role="tab"][aria-selected="true"] {{ background: {INK} !important; border-color: {INK} !important; }}
.stTabs [role="tab"][aria-selected="true"] p {{ color: #FFF8EF !important; }}
.stTabs [role="tab"]:after, .stTabs [role="tab"]:before, .stTabs [role="tablist"]:after, .stTabs [role="tablist"]:before,
.stTabs .react-aria-SelectionIndicator {{ display: none !important; }}

/* ---------- cards, pills, notes ---------- */
[data-testid="stVerticalBlockBorderWrapper"], [class*="st-key-card"] {{ background: {PAPER}; border: 1px solid {LINE} !important; border-radius: 22px !important;
        box-shadow: 0 12px 30px -22px rgba(31,58,50,.40); padding: 18px 20px 10px !important; }}
[data-testid="stPills"] button, [data-testid="stButtonGroup"] button {{ border-radius: 999px !important; }}
.ct {{ display: flex; gap: 12px; align-items: flex-start; margin: 4px 0 6px; }}
.ct .n {{ flex: none; width: 30px; height: 30px; border-radius: 50%; background: #FFF1E3; color: {CORAL}; font-weight: 800; font-size: 13px;
         display: flex; align-items: center; justify-content: center; }}
.ct .t {{ font-family: 'Fraunces', Georgia, serif; color: {INK}; font-size: 20px; font-weight: 600; line-height: 1.2; }}
.ct .s {{ color: {MUTED}; font-size: 13px; margin-top: 2px; }}
.post {{ background: #FFFDF8; border: 2px dashed #EBC9A8; border-radius: 22px; padding: 20px 24px 20px 24px; position: relative; margin: 6px 0 18px; }}
.post .stamp {{ position: absolute; right: 20px; top: 18px; width: 58px; height: 66px; border: 2px dotted {CORAL}; border-radius: 6px;
               display: flex; align-items: center; justify-content: center; background: #FFF1E3; transform: rotate(4deg); }}
.post .k {{ color: {CORAL}; font-size: 11px; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; }}
.post .t {{ font-family: 'Fraunces', Georgia, serif; color: {INK}; font-size: 22px; font-weight: 600; line-height: 1.3; margin: 6px 90px 0 0; }}
.stamps {{ display: grid; gap: 14px; margin: 4px 0 18px; }}
.sp {{ background: {PAPER}; border: 1px solid {LINE}; border-radius: 20px; padding: 16px 18px; }}
.sp .l {{ color: {MUTED}; font-size: 11.5px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; }}
.sp .v {{ font-family: 'Fraunces', Georgia, serif; color: {INK}; font-size: 34px; font-weight: 600; line-height: 1.1; margin-top: 4px; }}
.sp .n {{ color: {INK2}; font-size: 13px; margin-top: 4px; line-height: 1.4; }}
.chip {{ display: inline-block; font-size: 12px; font-weight: 700; border-radius: 999px; padding: 3px 10px; }}
.chip.m {{ background: #E3F2EC; color: {PINE}; }} .chip.n {{ background: #F3EEE6; color: {INK2}; }}
.chip.up {{ background: #E3F2EC; color: {PINE}; }} .chip.dn {{ background: #FDE8E3; color: #B43A27; }}
.countdown {{ display: inline-flex; align-items: center; gap: 10px; background: {INK}; color: #FFF8EF; border-radius: 999px;
             padding: 8px 18px 8px 10px; font-size: 13.5px; font-weight: 600; margin: 2px 0 14px; }}
.countdown b {{ background: {GOLD}; color: {INK}; border-radius: 999px; padding: 3px 10px; }}
table.ft {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
table.ft th {{ text-align: left; color: {MUTED}; font-size: 11.5px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase;
              padding: 8px 8px 10px 0; border-bottom: 2px solid {LINE}; }}
table.ft td {{ padding: 11px 8px 11px 0; border-bottom: 1px solid {GRID}; color: {INK}; vertical-align: middle; }}
table.ft td.r, table.ft th.r {{ text-align: right; }}
table.ft, table.ft tr, table.ft th, table.ft td {{ border-left: none !important; border-right: none !important; border-top: none !important; background: transparent; }}
.note {{ color: {MUTED}; font-size: 12.5px; line-height: 1.55; }}
.mc {{ background: {PAPER}; border: 1px solid {LINE}; border-radius: 20px; padding: 20px 22px; margin-bottom: 14px; }}
.mc .k {{ color: {CORAL}; font-size: 11px; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; }}
.mc h4 {{ font-family: 'Fraunces', Georgia, serif; color: {INK}; font-size: 19px; font-weight: 600; margin: 4px 0 8px; padding: 0; }}
.mc p {{ color: {INK2}; font-size: 14px; line-height: 1.6; margin: 0; }}
.foot {{ color: {MUTED}; font-size: 12.5px; text-align: center; margin-top: 34px; }}
@media (max-width: 1100px) {{ .pass {{ grid-template-columns: 1fr; }} .pass-stub {{ border-left: none; border-top: 2px dashed #E8D5BC; }}
  .tickets {{ grid-template-columns: repeat(2, 1fr); }} .fields {{ grid-template-columns: repeat(2, auto); }} }}
</style>
""", unsafe_allow_html=True)

ICON = {
    "plane": "M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z",
    "train": "M12 2c-4 0-8 .5-8 4v9.5C4 17.43 5.57 19 7.5 19L6 20.5v.5h2.23l2-2H14l2 2h2v-.5L16.5 19c1.93 0 3.5-1.57 3.5-3.5V6"
             "c0-3.5-3.58-4-8-4zM7.5 17c-.83 0-1.5-.67-1.5-1.5S6.67 14 7.5 14s1.5.67 1.5 1.5S8.33 17 7.5 17zm3.5-7H6V6h5v4zm2 0V6h5v4h-5z"
             "m3.5 7c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5z",
    "boat": "M20 21c-1.39 0-2.78-.47-4-1.32-2.44 1.71-5.56 1.71-8 0C6.78 20.53 5.39 21 4 21H2v2h2c1.38 0 2.74-.35 4-.99 2.52 1.29 5.48 1.29 "
            "8 0 1.26.65 2.62.99 4 .99h2v-2h-2zM3.95 19H4c1.6 0 3.02-.88 4-2 .98 1.12 2.4 2 4 2s3.02-.88 4-2c.98 1.12 2.4 2 4 2h.05l1.89-6.68"
            "c.08-.26.06-.54-.06-.78s-.34-.42-.6-.5L20 10.62V6c0-1.1-.9-2-2-2h-3V1H9v3H6c-1.1 0-2 .9-2 2v4.62l-1.29.42c-.26.08-.48.26-.6.5"
            "s-.15.52-.06.78L3.95 19zM6 6h12v3.97L12 8 6 9.97V6z",
    "hotel": "M7 13c1.66 0 3-1.34 3-3S8.66 7 7 7s-3 1.34-3 3 1.34 3 3 3zm12-6h-8v7H3V5H1v15h2v-3h18v3h2v-9c0-2.21-1.79-4-4-4z",
    "bag": "M20 6h-4V4c0-1.11-.89-2-2-2h-4c-1.11 0-2 .89-2 2v2H4c-1.11 0-1.99.89-1.99 2L2 19c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V8"
           "c0-1.11-.89-2-2-2zm-6 0h-4V4h4v2z",
}


def icon(name, color, size=22):
    return f"<svg width='{size}' height='{size}' viewBox='0 0 24 24' aria-hidden='true'><path fill='{color}' d='{ICON[name]}'/></svg>"


@st.cache_data
def load():
    t = {p.stem: pd.read_parquet(p) for p in DATA.glob("*.parquet")}
    for k in ("nataru_summary", "forecast_meta"):
        t[k] = json.loads((DATA / f"{k}.json").read_text(encoding="utf-8"))
    t["panel"]["period"] = pd.to_datetime(t["panel"]["period"])
    t["mode_share"]["period"] = pd.to_datetime(t["mode_share"]["period"])
    return t


T = load()
S, NM, HH, FC, BT = T["nataru_summary"], T["nataru_by_mode"], T["household_finances"], T["forecast_frozen"], T["backtest_mape"]
BASE_SCEN = "Jobs index holds at Nov 2026 level"
FRIENDLY = {"id_dom_dep_total": "Domestic flights", "id_rail_longdist_java": "Intercity rail, Java",
            "id_rail_outside_java": "Rail, Sumatra & Sulawesi", "id_sea_dep_5ports": "Inter-island ships",
            "id_trips_domestic": "Domestic tourist trips", "id_hotel_occ": "Star-hotel occupancy",
            "id_intl_dep_total": "International departures", "sg_visitors_air_id": "Indonesians flying to Singapore",
            "sg_outbound_air": "Singaporeans flying abroad", "sg_changi_pax": "Changi passengers"}
FC["label"] = FC["series_id"].map(FRIENDLY).fillna(FC["label"])
d25 = NM[NM.y == 2025].set_index("series_id")
share = {int(k): v for k, v in S["air_share_december"].items()}
f_dec = FC[(FC.period == "2026-12-01") & (FC.scenario == BASE_SCEN)].set_index("series_id")
h26, h25 = HH[HH.y == 2026].iloc[0], HH[HH.y == 2025].iloc[0]


def pct(x, nd=0):
    return f"{x*100:+.{nd}f}%".replace("-", "−")


def rng(lo, hi):
    f = lambda v: (f"{v*100:+.0f}%" if round(v * 100) != 0 else "0%").replace("-", "−")
    return f"{f(lo)} to {f(hi)}"


def tone(x):
    return PINE if x >= 0 else CORAL


def layout(fig, height=360, legend=True):
    fig.update_layout(template="plotly_white", height=height, paper_bgcolor=PAPER, plot_bgcolor=PAPER,
                      margin=dict(l=6, r=10, t=10, b=6), font=dict(color=INK2, size=12.5, family=FONT), showlegend=legend,
                      legend=dict(orientation="h", y=-0.18, x=0, font=dict(size=12.5)),
                      hoverlabel=dict(bgcolor=INK, bordercolor=INK, font=dict(family=FONT, color="#FFF8EF", size=13)))
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=LINE, tickfont=dict(color=MUTED), title_font=dict(color=MUTED, size=12))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=LINE, tickfont=dict(color=INK2), title_font=dict(color=MUTED, size=12))
    return fig


def card_title(n, title, sub=None):
    st.markdown(f"<div class='ct'><div class='n'>{n}</div><div><div class='t'>{title}</div>"
                + (f"<div class='s'>{sub}</div>" if sub else "") + "</div></div>", unsafe_allow_html=True)


def chart(fig, height=360, legend=True):
    st.plotly_chart(layout(fig, height, legend), width="stretch", config={"displayModeBar": False})


def postcard(kicker, text, ic="bag"):
    st.markdown(f"<div class='post'><div class='stamp'>{icon(ic, CORAL, 28)}</div><div class='k'>{kicker}</div>"
                f"<div class='t'>{text}</div></div>", unsafe_allow_html=True)


def stamps(items):
    html = "".join(f"<div class='sp'><div class='l'>{i['l']}</div><div class='v' style='color:{i.get('c', INK)}'>{i['v']}</div>"
                   f"<div class='n'>{i.get('n', '')}</div></div>" for i in items)
    st.markdown(f"<div class='stamps' style='grid-template-columns:repeat({len(items)},1fr)'>{html}</div>", unsafe_allow_html=True)


# ------------------------------------------------------------------ hero: boarding pass
garland = "".join(f"<i style='background:{c}'></i>" for c in [GOLD, CORAL, "#FDF6EA", PINE, GOLD, CORAL, "#FDF6EA", SKY] * 2)
fl, rj, sh = d25.loc["id_dom_dep_total", "dec_yoy"], d25.loc["id_rail_longdist_java", "dec_yoy"], d25.loc["id_sea_dep_5ports", "dec_yoy"]
st.markdown(f"""
<div class="pass">
  <div class="pass-main">
    <div class="pass-top"><div class="brand">Boarding pass · <b>Nataru</b> 2026/27 · Christmas &amp; New Year</div><div class="garland">{garland}</div></div>
    <div class="pass-body">
      <h1>Nataru <em>under</em> pressure</h1>
      <p class="q">Money feels tighter for many households. Do people skip the Christmas and New Year holiday, or do they travel
      differently? Every public mode in Indonesia, compared with Singapore, next to how households say they are doing.</p>
      <div class="route">
        <div class="city"><small>From</small>Tighter budgets</div>
        <div class="path"><span>{icon('plane', CORAL, 28)}</span></div>
        <div class="city"><small>To</small>Home for the holidays</div>
      </div>
      <div class="fields">
        <div><div class="k">Modes</div><div class="v">Air · Rail · Sea · Hotels</div></div>
        <div><div class="k">Markets</div><div class="v">Indonesia · Singapore</div></div>
        <div><div class="k">Data</div><div class="v">BPS · Bank Indonesia · SingStat</div></div>
        <div><div class="k">Forecast locked</div><div class="v">{T['forecast_meta']['made_on']}</div></div>
      </div>
      <div class="btns"><a class="pri" href="{DECK_URL}" target="_blank">Read the deck</a><a class="sec" href="{REPO_URL}" target="_blank">GitHub</a><a class="sec" href="{NOTEBOOKS_URL}" target="_blank">Notebooks</a></div>
    </div>
  </div>
  <div class="pass-stub">
    <div class="k">The short answer</div>
    <div class="ans">People still go home. Just not by plane.</div>
    <div class="stubrow"><span>Domestic flights</span><b style="color:{tone(fl)}">{pct(fl)}</b></div>
    <div class="stubrow"><span>Intercity rail, Java</span><b style="color:{tone(rj)}">{pct(rj)}</b></div>
    <div class="stubrow"><span>Inter-island ships</span><b style="color:{tone(sh)}">{pct(sh)}</b></div>
    <div class="stubrow"><span>Flying's share of trips</span><b>{share[2018]*100:.0f}% → {share[2025]*100:.0f}%</b></div>
    <div class="barcode"><div></div><span>DEC 2025 VS DEC 2024 · BPS</span></div>
  </div>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ itinerary tickets
TICKETS = [("id_dom_dep_total", "plane", CORAL), ("id_rail_longdist_java", "train", PINE), ("id_rail_outside_java", "train", SKY),
           ("id_sea_dep_5ports", "boat", PLUM), ("id_hotel_occ", "hotel", GOLD)]
tk = []
for sid, ic, col in TICKETS:
    v = d25.loc[sid, "dec_yoy"]
    fr = f_dec.loc[sid]
    fc = f"Forecast Dec 2026: <b>{pct(fr.yoy_forecast)}</b>" if fr.method == "model" else "Forecast Dec 2026: <b>same as last year</b>"
    tk.append(f"<div class='tk'><div class='ic' style='background:{col}1F'>{icon(ic, col)}</div><div class='nm'>{FRIENDLY[sid]}</div>"
              f"<div class='big' style='color:{tone(v)}'>{pct(v)}</div><div class='cap'>Nataru 2025 vs 2024</div>"
              f"<div class='fc'>{fc}</div></div>")
st.markdown("<div class='h2'>Your Nataru itinerary, by mode</div><div class='h2sub'>December average daily volume vs the December "
            "before (hotels: occupancy rate), and the locked forecast for this December</div>"
            f"<div class='tickets'>{''.join(tk)}</div>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["How people travelled", "Household budgets", "Nataru 2026 forecast", "Explore the data", "How it works"])

# ------------------------------------------------------------------ 1. modes
with tab1:
    seasons = {2025: "Nataru 2025", 2024: "2024", 2023: "2023", 2019: "2019", 2018: "2018"}
    season = st.pills("Season", list(seasons), default=2025, format_func=lambda y: seasons[y], selection_mode="single") or 2025
    order = ["id_dom_dep_total", "id_rail_longdist_java", "id_rail_outside_java", "id_sea_dep_5ports", "id_trips_domestic",
             "id_hotel_occ", "id_outbound_air", "id_rail_commuter_jkt", "sg_visitors_air_id", "sg_outbound_air"]
    d = NM[(NM.y == season) & NM.series_id.isin(order)].set_index("series_id").reindex(order).dropna(subset=["dec_yoy"])
    dd = d.iloc[::-1]
    l, r = st.columns([1.25, 1], gap="medium")
    with l:
        with st.container(border=True, key="card_1"):
            card_title(1, f"December {season}: who gained, who lost", "Change vs the December before, average daily volume")
            fig = go.Figure(go.Bar(x=dd.dec_yoy * 100, y=dd["mode"], orientation="h", marker_color=[tone(v) for v in dd.dec_yoy],
                                   marker_cornerradius=6, text=[pct(v) for v in dd.dec_yoy], textposition="outside", cliponaxis=False,
                                   textfont=dict(color=INK, size=13), hovertemplate="%{y}: %{x:+.1f}%<extra></extra>"))
            fig.add_vline(x=0, line=dict(color=INK2, width=1))
            lo, hi = dd.dec_yoy.min() * 100, dd.dec_yoy.max() * 100
            fig.update_xaxes(title="%  (green = up, coral = down)", range=[min(lo, 0) - 9, max(hi, 0) + 9])
            fig.update_layout(bargap=0.35)
            chart(fig, 440, legend=False)
    with r:
        with st.container(border=True, key="card_2"):
            card_title(2, "Holiday month vs ordinary months", "Year-on-year change: September–November (dot) to December (circle)")
            fig = go.Figure()
            for _, row in dd.iterrows():
                fig.add_scatter(x=[row.son_yoy * 100, row.dec_yoy * 100], y=[row["mode"]] * 2, mode="lines",
                                line=dict(color=SAND, width=3), showlegend=False, hoverinfo="skip")
            fig.add_scatter(x=dd.son_yoy * 100, y=dd["mode"], mode="markers", name="Sep–Nov", marker=dict(color=SAND, size=11),
                            hovertemplate="%{y}<br>Sep–Nov: %{x:+.1f}%<extra></extra>")
            fig.add_scatter(x=dd.dec_yoy * 100, y=dd["mode"], mode="markers", name="December (Nataru)",
                            marker=dict(color=[tone(v) for v in dd.dec_yoy], size=14, line=dict(color=PAPER, width=2)),
                            hovertemplate="%{y}<br>December: %{x:+.1f}%<extra></extra>")
            fig.add_vline(x=0, line=dict(color=INK2, width=1))
            fig.update_xaxes(title="%")
            chart(fig, 440)
    lo2, ro2 = st.columns([1.25, 1], gap="medium")
    with lo2:
        with st.container(border=True, key="card_3"):
            card_title(3, "Flying's share of intercity Nataru trips", "December: flights ÷ (flights + intercity rail + ships); 2020–21 left out")
            ms = T["mode_share"]
            dec = ms[(ms.period.dt.month == 12) & ~ms.period.dt.year.isin([2020, 2021])]
            fig = go.Figure(go.Scatter(x=dec.period.dt.year.astype(str), y=dec.air_share * 100, mode="lines+markers+text",
                                       text=[f"{v*100:.0f}%" for v in dec.air_share], textposition="top center",
                                       textfont=dict(color=INK, size=13), fill="tozeroy", fillcolor="rgba(226,85,63,0.10)",
                                       line=dict(color=CORAL, width=3, shape="spline"), marker=dict(size=9, color=CORAL, line=dict(color=PAPER, width=2)),
                                       hovertemplate="December %{x}: %{y:.1f}%<extra></extra>"))
            fig.update_yaxes(title="Air share, %", range=[0, 62]); fig.update_xaxes(type="category", range=[-0.45, len(dec) - 0.55])
            chart(fig, 320, legend=False)
    with ro2:
        postcard("Postcard from Nataru 2025", f"Total trips still rose {pct(d25.loc['id_trips_domestic','dec_yoy'])}. Travellers swapped "
                 f"the plane for the train ({pct(rj)}) and the ferry ({pct(sh)}), and stayed fewer nights in hotels "
                 f"({pct(d25.loc['id_hotel_occ','dec_yoy'])}).", "train")
        st.markdown(f"<div class='note'>In ordinary months (September–November 2025) domestic tourist trips grew "
                    f"{pct(d25.loc['id_trips_domestic','son_yoy'])}; in December only {pct(d25.loc['id_trips_domestic','dec_yoy'])}. "
                    "The holiday still happened, but it added less on top of normal travel than before.</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ 2. households
with tab2:
    stamps([
        {"l": "All households", "v": f"{h26.id_cci:.0f}", "n": f"Consumer confidence, Sep–Nov 2026 · {h26.id_cci - h25.id_cci:+.1f} vs 2025"},
        {"l": "Spending Rp1–2m a month", "v": f"{h26.id_cci_low:.0f}", "c": CORAL, "n": f"{h26.id_cci_low - h25.id_cci_low:+.1f} vs 2025 · lowest since 2020"},
        {"l": "Spending over Rp5m", "v": f"{h26.id_cci_high:.0f}", "c": PINE, "n": f"{h26.id_cci_high - h25.id_cci_high:+.1f} vs 2025"},
        {"l": "Share of income saved", "v": f"{h26.id_saving_share:.1f}%", "n": "about 19–20% before COVID"},
    ])
    h = HH[HH.y >= 2015]
    l, r = st.columns([1.25, 1], gap="medium")
    with l:
        with st.container(border=True, key="card_4"):
            card_title(1, "Confidence by monthly household spending", "Bank Indonesia Consumer Survey, Sep–Nov average · 100 = neutral")
            fig = go.Figure()
            groups = [("id_cci_lowmid", "Rp2.1–3m", SAND, 1.6), ("id_cci_mid", "Rp3.1–4m", SAND, 1.6), ("id_cci_uppermid", "Rp4.1–5m", SAND, 1.6),
                      ("id_cci_low", "Rp1–2m", CORAL, 3.5), ("id_cci_high", "Over Rp5m", PINE, 3.5)]
            for c, n, col, w in groups:
                fig.add_scatter(x=h.y, y=h[c], name=n, mode="lines", line=dict(color=col, width=w, shape="spline"),
                                hovertemplate=f"{n}, %{{x}}: %{{y:.1f}}<extra></extra>")
            for c, n, col in [("id_cci_low", "Rp1–2m", CORAL), ("id_cci_high", "Over Rp5m", PINE)]:
                fig.add_annotation(x=2026, y=h[c].iloc[-1], text=f"<b>{n}: {h[c].iloc[-1]:.0f}</b>", showarrow=False, xanchor="left",
                                   xshift=8, font=dict(color=col, size=12.5))
            fig.add_hline(y=100, line=dict(color=MUTED, dash="dot", width=1))
            fig.update_xaxes(range=[2014.6, 2028.2])
            chart(fig, 400)
    with r:
        with st.container(border=True, key="card_5"):
            card_title(2, "Share of income saved", "Sep–Nov average, %")
            fig = go.Figure(go.Bar(x=h.y, y=h.id_saving_share, marker_color=[SAND if y < 2026 else GOLD for y in h.y], marker_cornerradius=6,
                                   text=[f"{v:.0f}" for v in h.id_saving_share], textposition="outside", textfont=dict(color=INK2, size=12),
                                   hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
            fig.update_yaxes(range=[0, 24], title="%")
            chart(fig, 400, legend=False)
    l, r = st.columns([1.25, 1], gap="medium")
    with l:
        with st.container(border=True, key="card_6"):
            card_title(3, "Jobs and income, as households see them", "Sep–Nov average · 100 = neutral")
            fig = go.Figure()
            fig.add_scatter(x=h.y, y=h.id_cci_jobs_now, name="Job availability", mode="lines+markers", line=dict(color=SKY, width=3, shape="spline"))
            fig.add_scatter(x=h.y, y=h.id_cci_income_now, name="Current income", mode="lines+markers", line=dict(color=PLUM, width=3, shape="spline"))
            fig.add_hline(y=100, line=dict(color=MUTED, dash="dot", width=1))
            chart(fig, 340)
    with r:
        postcard("Postcard from the household budget", "The headline index still says 'optimistic'. Split by spending, the households "
                 "on Rp1–2 million a month are back to 2020 levels, and everyone saves less than before COVID.", "bag")

# ------------------------------------------------------------------ 3. forecast
with tab3:
    meta = T["forecast_meta"]
    weeks = (date(2027, 2, 1) - date.today()).days // 7
    msg = (f"BPS releases December data in early February 2027, about <b>{weeks} weeks</b> away. This forecast will be scored then, win or lose."
           if weeks > 0 else "December 2026 actuals should now be out: run <b>src/check_forecast.py</b> to score this forecast.")
    st.markdown(f"<div class='countdown'>{icon('bag', GOLD, 20)}<span>{msg}</span></div>", unsafe_allow_html=True)
    c1, c2 = st.columns([1.3, 1])
    with c1:
        scen = st.pills("Job-market scenario", list(FC.scenario.unique()), default=BASE_SCEN, selection_mode="single") or BASE_SCEN
    with c2:
        month = st.pills("Month", ["2026-11-01", "2026-12-01", "2027-01-01"], default="2026-12-01", selection_mode="single",
                         format_func=lambda m: {"2026-11-01": "Nov 2026", "2026-12-01": "Dec 2026 · Nataru", "2027-01-01": "Jan 2027"}[m]) or "2026-12-01"
    f = FC[(FC.scenario == scen) & (FC.period == month)].copy()
    f["lo"] = f.lo80 / f.same_month_last_year - 1
    f["hi"] = f.hi80 / f.same_month_last_year - 1
    f = f.sort_values("yoy_forecast")
    l, r = st.columns([1.25, 1], gap="medium")
    with l:
        with st.container(border=True, key="card_7"):
            card_title(1, "Where each series is heading", "Dot = forecast vs the same month last year · band = 80% interval · grey = last year's level")
            fig = go.Figure()
            for _, row in f.iterrows():
                c = SAND if row.method != "model" else tone(row.yoy_forecast)
                fig.add_scatter(x=[row.lo * 100, row.hi * 100], y=[row.label] * 2, mode="lines", line=dict(color=c, width=12),
                                opacity=0.28, showlegend=False, hoverinfo="skip")
                fig.add_scatter(x=[row.yoy_forecast * 100], y=[row.label], mode="markers+text", text=[pct(row.yoy_forecast) if row.method == "model" else "same"],
                                textposition="top center", textfont=dict(color=INK, size=12),
                                marker=dict(color=c, size=14, line=dict(color=PAPER, width=2)), showlegend=False,
                                hovertemplate=f"{row.label}: %{{x:+.1f}}%<br>80%: {rng(row.lo, row.hi)}<extra></extra>")
            fig.add_vline(x=0, line=dict(color=INK2, width=1))
            fig.update_xaxes(title="%")
            chart(fig, 500, legend=False)
    with r:
        with st.container(border=True, key="card_8"):
            card_title(2, "The forecast, in numbers")
            rows = "".join(
                f"<tr><td>{x.label}</td><td class='r'><span class='chip {'n' if x.method != 'model' else ('up' if x.yoy_forecast >= 0 else 'dn')}'>"
                f"{pct(x.yoy_forecast, 1) if x.method == 'model' else 'same'}</span></td>"
                f"<td class='r'>{rng(x.lo, x.hi)}</td>"
                f"<td><span class='chip {'m' if x.method == 'model' else 'n'}'>{'model' if x.method == 'model' else 'last year'}</span></td></tr>"
                for x in f.iloc[::-1].itertuples())
            st.markdown(f"<table class='ft'><tr><th>Series</th><th class='r'>vs last year</th><th class='r'>80% interval</th><th>Method</th></tr>"
                        f"{rows}</table>", unsafe_allow_html=True)
            st.markdown("<div class='note' style='margin:12px 0 10px'>Hotels are an occupancy rate. Scenarios only change January, when the "
                        f"job index enters the model (last value {meta['jobs_index_last']['value']} in {meta['jobs_index_last']['period'][:7]}).</div>",
                        unsafe_allow_html=True)
    with st.container(border=True, key="card_9"):
        card_title(3, "Did the model earn its place?", "Average error over 12 rolling backtests, 1–5 months ahead, vs simply repeating last year")
        b = BT.copy()
        b["label"] = b.series_id.map(FRIENDLY)
        b = b.sort_values("model", ascending=False)
        fig = go.Figure()
        fig.add_bar(y=b.label, x=b.seasonal_naive * 100, orientation="h", name="Same month last year", marker_color=SAND, marker_cornerradius=5)
        fig.add_bar(y=b.label, x=b.model * 100, orientation="h", name="Holiday-aware model", marker_color=PINE, marker_cornerradius=5)
        xmax = max(b.model.max(), b.seasonal_naive.max()) * 100
        for lb, m, n in zip(b.label, b.model, b.seasonal_naive):
            win = m < n
            fig.add_annotation(x=xmax * 1.03, y=lb, text=f"<b>{'model wins' if win else 'last year wins'}</b>", showarrow=False, xanchor="left",
                               font=dict(color=PINE if win else MUTED, size=12.5))
        fig.update_xaxes(range=[0, xmax * 1.22])
        fig.update_layout(barmode="group", bargap=0.3, bargroupgap=0.08)
        fig.update_xaxes(title="Mean absolute % error (lower is better)")
        chart(fig, 430)

# ------------------------------------------------------------------ 4. explorer
with tab4:
    p = T["panel"]
    labels = p[["series_id", "label", "group"]].drop_duplicates().sort_values(["group", "label"])
    demand = labels[~labels.series_id.str.startswith(("id_cci", "id_saving"))]
    lab = demand.set_index("series_id").label.copy()
    lab.update(pd.Series(FRIENDLY))
    default = [x for x in ["id_dom_dep_total", "id_rail_longdist_java", "id_sea_dep_5ports"] if x in set(demand.series_id)]
    c1, c2 = st.columns([2, 1])
    with c1:
        pick = st.multiselect("Series", demand.series_id.tolist(), default=default, format_func=lambda s: lab[s])
    with c2:
        view = st.pills("View", ["Year-on-year change", "Monthly level"], default="Year-on-year change", selection_mode="single") or "Year-on-year change"
    with st.container(border=True, key="card_10"):
        card_title("✦", view, "Gold bands = December (Nataru)")
        fig = go.Figure()
        cols = [CORAL, PINE, SKY, GOLD, PLUM, SAND]
        yoy = view.startswith("Year")
        for i, sid in enumerate(pick):
            s = p[p.series_id == sid].set_index("period")["value"].sort_index()
            y = ((s / s.shift(12) - 1) * 100).loc["2024-01":] if yoy else s
            fig.add_scatter(x=y.index, y=y, name=lab[sid], mode="lines", line=dict(color=cols[i % len(cols)], width=2.8))
        if yoy:
            fig.add_hline(y=0, line=dict(color=INK2, width=1))
        for yy in (range(2024, 2027) if yoy else range(2015, 2026)):
            fig.add_vrect(x0=f"{yy}-11-20", x1=f"{yy}-12-31", fillcolor=GOLD, opacity=0.14, line_width=0, layer="below")
        fig.update_yaxes(title="% vs a year earlier" if yoy else "Monthly volume")
        fig.update_layout(legend=dict(y=-0.25))
        chart(fig, 460)

# ------------------------------------------------------------------ 5. method
with tab5:
    cards = [
        ("The question", "Skip the trip, or travel differently?", "Every public transport mode the statistics cover, not one airline, next to how households say they are doing."),
        ("Data", "Public, monthly, official", "BPS: air by airport, rail by segment, inter-island ships, domestic tourist trips, hotels, trips abroad. Bank Indonesia Consumer Survey: confidence by spending group, jobs, income, savings. SingStat: Changi, Singaporeans abroad, visitors by country."),
        ("Nataru measures", "December against December", "December vs the December before (average daily volume), September–November as the ordinary-month benchmark, and flying's share of intercity trips."),
        ("Forecast model", "Calendar first, economy second", "Year-on-year growth with AR(1) errors on moving holidays (Ramadan, Lebaran, Chinese New Year, Idul Adha) and the Bank Indonesia job-availability index. COVID comparisons excluded."),
        ("Backtest and rule", "Earn it or step aside", "12 rolling origins, 1–5 months ahead, against 'same month last year'. Where the model lost, the locked forecast uses last year's level instead."),
        ("Limitations", "Associations, not causes", "Fleet and fares shape air travel too; cars and buses are not in the data; tourist-trip counts changed method after 2019; ships cover 5 main ports; hotels are star hotels."),
    ]
    l, r = st.columns(2, gap="medium")
    for i, (k, hd, tx) in enumerate(cards):
        (l if i % 2 == 0 else r).markdown(f"<div class='mc'><div class='k'>{k}</div><h4>{hd}</h4><p>{tx}</p></div>", unsafe_allow_html=True)

st.markdown(f"<div class='foot'>Selamat Natal dan Tahun Baru · Data: BPS-Statistics Indonesia, Bank Indonesia, SingStat (public) · "
            f"Built by Febri Faresi · <a href='{REPO_URL}' target='_blank'>source code</a></div>", unsafe_allow_html=True)
