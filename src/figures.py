"""Figures for notebooks, dashboard and deck -> reports/figures/*.png

Run after the pipeline:  python src/figures.py
"""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from config import REPORTS, SILVER

FIG = REPORTS / "figures"
INK, INK2, GRID, NEUTRAL = "#191919", "#666666", "#e6e6e6", "#9c9c9c"
BLUE, ORANGE, GREEN, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
SRC = "Sources: BPS (Statistics Indonesia), Bank Indonesia Consumer Survey, SingStat."
plt.rcParams["font.family"] = "DejaVu Sans"


def style(ax, title, subtitle=None, grid="y"):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9, length=0)
    if grid:
        ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=22 if subtitle else 10, fontweight="bold")
    if subtitle:
        ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=9, color=INK2)


def save(fig, name, source=SRC, y=-0.04):
    fig.text(0.01, y, source, fontsize=7.5, color=INK2)
    fig.savefig(FIG / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fig_nataru_2025():
    t = pd.read_csv(REPORTS / "nataru_by_mode.csv")
    keep = ["id_dom_dep_total", "id_rail_longdist_java", "id_rail_outside_java", "id_sea_dep_5ports",
            "id_trips_domestic", "id_hotel_occ", "id_outbound_air", "sg_visitors_air_id"]
    d = t[(t.y == 2025) & t.series_id.isin(keep)].set_index("series_id").loc[keep].iloc[::-1]
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    y = np.arange(len(d))
    cols = [ORANGE if v < 0 else BLUE for v in d.dec_yoy]
    ax.barh(y, d.dec_yoy * 100, color=cols, height=0.62)
    for yi, v in zip(y, d.dec_yoy):
        ax.text(v * 100 + (0.8 if v >= 0 else -0.8), yi, f"{v*100:+.0f}%", va="center", ha="left" if v >= 0 else "right",
                fontsize=9, color=INK)
    ax.axvline(0, color=INK2, linewidth=1)
    ax.set_yticks(y, d["mode"], fontsize=9, color=INK)
    ax.set_xlim(min(d.dec_yoy) * 100 - 9, max(d.dec_yoy) * 100 + 9)
    ax.set_xlabel("December 2025 vs December 2024, %", fontsize=9, color=INK2)
    style(ax, "Nataru 2025: fewer flights, more trains and ships",
          "Change in average daily volume (hotels: occupancy rate); blue = up, orange = down", grid="x")
    save(fig, "nataru_2025_by_mode.png")


def fig_air_share():
    ms = pd.read_csv(REPORTS / "mode_share.csv", parse_dates=["period"])
    dec = ms[ms.period.dt.month == 12]
    dec = dec[~dec.period.dt.year.isin([2020, 2021])]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    x = dec.period.dt.year
    ax.plot(x, dec.air_share * 100, color=ORANGE, linewidth=2.5, marker="o", markersize=6)
    for xi, v in zip(x, dec.air_share):
        ax.text(xi, v * 100 + 1.2, f"{v*100:.0f}%", ha="center", fontsize=9, color=INK)
    ax.set_ylim(25, 60); ax.set_xticks(list(x))
    ax.set_ylabel("Air share of intercity trips, %", fontsize=9, color=INK2)
    style(ax, "Flying's share of Nataru trips keeps falling",
          "December: domestic flights / (flights + intercity rail + inter-island ships). 2020-21 left out (COVID)")
    save(fig, "air_share_december.png")


def fig_household():
    hh = pd.read_csv(REPORTS / "household_finances.csv")
    hh = hh[hh.y >= 2015]
    fig, axs = plt.subplots(1, 2, figsize=(12, 4), gridspec_kw={"wspace": 0.32})
    ax = axs[0]
    ax.plot(hh.y, hh.id_cci_high, color=BLUE, linewidth=2.5, marker="o", markersize=4, label="Spending > Rp5m / month")
    ax.plot(hh.y, hh.id_cci_low, color=ORANGE, linewidth=2.5, marker="o", markersize=4, label="Spending Rp1-2m / month")
    ax.axhline(100, color=INK2, linewidth=1, linestyle=(0, (4, 3)))
    ax.text(2026.4, 100, "neutral", fontsize=8, color=INK2, va="center")
    for col, c in [("id_cci_high", BLUE), ("id_cci_low", ORANGE)]:
        ax.text(2026.2, hh[col].iloc[-1], f"{hh[col].iloc[-1]:.0f}", va="center", fontsize=9, color=c)
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
    ax.set_ylabel("Consumer confidence index", fontsize=9, color=INK2)
    style(ax, "Lower-income confidence: lowest since 2020", "Consumer confidence by monthly spending, Sep-Nov average")
    ax = axs[1]
    ax.bar(hh.y, hh.id_saving_share, color=[NEUTRAL if y < 2026 else BLUE for y in hh.y], width=0.65)
    for xi, v in zip(hh.y, hh.id_saving_share):
        ax.text(xi, v + 0.3, f"{v:.0f}", ha="center", fontsize=8, color=INK)
    ax.set_ylim(0, 23); ax.set_ylabel("% of income saved", fontsize=9, color=INK2)
    style(ax, "Households save less than before COVID", "Share of income saved, Sep-Nov average")
    save(fig, "household_finances.png", source="Source: Bank Indonesia Consumer Survey (November 2026 release).", y=-0.13)


def fig_modes_monthly():
    p = pd.read_parquet(SILVER / "panel.parquet")
    ids = {"id_dom_dep_total": ("Domestic flights", ORANGE), "id_rail_longdist_java": ("Intercity rail, Java", BLUE),
           "id_trips_domestic": ("Domestic tourist trips", GREEN)}
    fig, ax = plt.subplots(figsize=(9, 3.8))
    for sid, (lab, c) in ids.items():
        s = p[p.series_id == sid].set_index("period")["value"].sort_index()
        s.index = pd.to_datetime(s.index)
        yoy = (s / s.shift(12) - 1).loc["2024-01":] * 100
        r = yoy.rolling(3).mean()
        ax.plot(r.index, r, color=c, linewidth=2.3, label=lab)
    ax.axhline(0, color=INK2, linewidth=1)
    ax.set_ylabel("Year-on-year change, %, 3-month average", fontsize=9, color=INK2)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right", ncol=3)
    style(ax, "People still travel, just not by plane", "Monthly volumes vs the same month a year earlier, Indonesia")
    save(fig, "modes_monthly_yoy.png")


def fig_holidays():
    d = pd.read_csv(REPORTS / "drivers.csv")
    keep = {"id_dom_dep_total": "Domestic flights", "id_rail_longdist_java": "Intercity rail, Java",
            "id_rail_outside_java": "Rail, Sumatra & Sulawesi", "id_hotel_occ": "Hotel occupancy",
            "sg_visitors_air_id": "Indonesians to Singapore"}
    w = d[d.effect.isin(["ramadan", "lebaran_post"]) & d.series_id.isin(keep)].pivot(index="series_id", columns="effect", values="estimate").loc[list(keep)]
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    y = np.arange(len(w))[::-1]
    ax.barh(y + 0.18, w.lebaran_post * 100, height=0.34, color=BLUE, label="Week after Lebaran (arus balik)")
    ax.barh(y - 0.18, w.ramadan * 100, height=0.34, color=ORANGE, label="Fasting weeks of Ramadan")
    for yi, a, b in zip(y, w.lebaran_post, w.ramadan):
        ax.text(a * 100 + 0.6, yi + 0.18, f"{a*100:+.0f}%", va="center", fontsize=8.5, color=INK)
        ax.text(b * 100 - 0.6, yi - 0.18, f"{b*100:+.0f}%", va="center", ha="right", fontsize=8.5, color=INK)
    ax.axvline(0, color=INK2, linewidth=1)
    ax.set_yticks(y, [keep[s] for s in w.index], fontsize=9, color=INK)
    ax.set_xlim(-25, 38)
    ax.set_xlabel("Effect on a month's average daily volume when the whole window falls in it, %", fontsize=9, color=INK2)
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.45, -0.17), ncol=2)
    style(ax, "Why the calendar matters for every forecast", "Estimated from year-on-year growth, 2017-2026", grid="x")
    save(fig, "holiday_effects.png", y=-0.2)


def fig_forecast():
    f = pd.read_csv(REPORTS / "forecast_frozen.csv")
    t = pd.read_csv(REPORTS / "nataru_by_mode.csv")
    keep = {"id_dom_dep_total": "Domestic flights", "id_rail_longdist_java": "Intercity rail, Java",
            "id_rail_outside_java": "Rail, Sumatra & Sulawesi", "id_hotel_occ": "Hotel occupancy",
            "id_intl_dep_total": "International departures", "sg_visitors_air_id": "Indonesians to Singapore",
            "id_sea_dep_5ports": "Inter-island ships", "id_trips_domestic": "Domestic tourist trips"}
    m = f[(f.period == "2026-12-01") & (f.scenario == "Jobs index holds at Nov 2026 level")].set_index("series_id").loc[list(keep)]
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    y = np.arange(len(m))[::-1]
    lo = m.lo80 / m.same_month_last_year - 1; hi = m.hi80 / m.same_month_last_year - 1
    for yi, (sid, r), l, h in zip(y, m.iterrows(), lo, hi):
        c = NEUTRAL if r.method != "model" else (ORANGE if r.yoy_forecast < 0 else BLUE)
        ax.plot([l * 100, h * 100], [yi, yi], color=c, linewidth=6, alpha=0.25, solid_capstyle="round")
        ax.plot(r.yoy_forecast * 100, yi, "o", color=c, markersize=8)
        ax.text(h * 100 + 1, yi, f"{r.yoy_forecast*100:+.0f}%" + ("" if r.method == "model" else "  (last year's level)"),
                va="center", fontsize=8.5, color=INK)
        prev = t[(t.series_id == sid) & (t.y == 2025)].dec_yoy
        if len(prev) and np.isfinite(prev.iloc[0]):
            ax.plot(prev.iloc[0] * 100, yi, marker="|", color=INK2, markersize=12, mew=1.5)
    ax.axvline(0, color=INK2, linewidth=1)
    ax.set_yticks(y, [keep[s] for s in m.index], fontsize=9, color=INK)
    ax.set_xlabel("December 2026 vs December 2025, %  (dot = forecast, band = 80% interval, | = last Nataru's change)",
                  fontsize=8.5, color=INK2)
    style(ax, "Nataru 2026/27 forecast: the shift away from flying continues",
          "Frozen 17 Dec 2026, before any December data; grey = series where last year's level forecasts best", grid="x")
    save(fig, "forecast_nataru_2026.png")


def fig_backtest():
    a = pd.read_csv(REPORTS / "backtest_mape.csv").set_index("series_id")
    names = {"id_dom_dep_total": "Domestic flights", "id_rail_longdist_java": "Intercity rail, Java",
             "id_rail_outside_java": "Rail, Sumatra & Sulawesi", "id_hotel_occ": "Hotel occupancy",
             "id_intl_dep_total": "International departures", "sg_visitors_air_id": "Indonesians to Singapore",
             "id_sea_dep_5ports": "Inter-island ships", "id_trips_domestic": "Domestic tourist trips",
             "sg_changi_pax": "Changi passengers", "sg_outbound_air": "Singaporeans flying abroad"}
    a = a.loc[list(names)]
    best_base = a[["seasonal_naive", "seasonal_naive_growth"]].min(axis=1)
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    y = np.arange(len(a))[::-1]
    ax.barh(y + 0.18, a.model * 100, height=0.34, color=BLUE, label="Model")
    ax.barh(y - 0.18, best_base * 100, height=0.34, color=NEUTRAL, label="Same month last year (best baseline)")
    ax.set_yticks(y, [names[s] for s in a.index], fontsize=9, color=INK)
    ax.set_xlabel("Mean absolute % error, 12 origins x 1-5 months ahead", fontsize=9, color=INK2)
    ax.legend(frameon=False, fontsize=8.5, loc="lower right")
    style(ax, "Where the model earns its place", "Backtest Jun 2025 - Oct 2026 origins; shorter bar = more accurate", grid="x")
    save(fig, "backtest.png")


if __name__ == "__main__":
    FIG.mkdir(parents=True, exist_ok=True)
    for f in [fig_nataru_2025, fig_air_share, fig_household, fig_modes_monthly, fig_holidays, fig_forecast, fig_backtest]:
        f(); print("[ok]", f.__name__)
