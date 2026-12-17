"""Build and execute the narrative notebooks in notebooks/.
Run after the pipeline and figures:  python src/build_notebooks.py
"""
import sys

import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

from config import ROOT

NB = ROOT / "notebooks"
SETUP = """import sys, json, warnings
from pathlib import Path
sys.path.insert(0, str(Path.cwd().parent / "src"))
warnings.filterwarnings("ignore")
import polars as pl, pandas as pd, numpy as np
from IPython.display import Image, display
pl.Config.set_tbl_cols(20); pl.Config.set_tbl_width_chars(200); pl.Config.set_fmt_str_lengths(60); pl.Config.set_tbl_rows(40)
ROOT = Path.cwd().parent
SILVER, GOLD, REPORTS, FIG = ROOT/"data"/"silver", ROOT/"data"/"gold", ROOT/"reports", ROOT/"reports"/"figures"
"""


def md(s):
    return nbf.v4.new_markdown_cell(s.strip())


def code(s):
    return nbf.v4.new_code_cell(s.strip())


def fig(name):
    return code(f'display(Image(filename=str(FIG / "{name}"), width=900))')


def nb_data():
    return [
        md("""
# 01 · Data: every way Indonesians travel at Nataru, plus how households are doing

**Project:** Nataru Under Pressure. Does a weaker economy stop people in Southeast Asia from travelling at Christmas and New Year (*Natal dan Tahun Baru*, Nataru), or do they travel differently?

To answer that, one airline or one mode is not enough. People who skip a flight may take the train, a ship or the car. So the data covers every mode the public statistics offer, and the household side that tells us how tight money is.

| Source | What | Monthly coverage |
|---|---|---|
| BPS (Statistics Indonesia) | domestic and international air passengers by main airport | 2017 – Oct 2026 |
| BPS | rail passengers: intercity Java, Sumatra & Sulawesi, Jakarta commuter, MRT, LRT, high-speed rail | 2015 – Oct 2026 |
| BPS | inter-island ship passengers, 5 main ports | 2017 – Oct 2026 |
| BPS | domestic tourist trips by destination province (all modes, mobile-positioning based) | 2019 – Oct 2026 |
| BPS | star-hotel occupancy by province; Indonesians' trips abroad; foreign visitors by passport | 2017 / 2022 – Oct 2026 |
| Bank Indonesia Consumer Survey | consumer confidence overall and by spending group, income, jobs, share of income saved | 2012 – **Nov 2026** |
| SingStat | Changi traffic, Singapore residents' trips abroad, visitor arrivals by country | 2010 – Oct 2026 |

**How it was collected.** No API key, no paid data: the BPS tables were read from the rendered table pages year by year, SingStat through its public table API, Bank Indonesia's survey from its published workbook. Each source lands as a raw file in `data/raw/`, unchanged.
"""),
        code(SETUP),
        md("""
## Bronze → silver

- **Bronze** (`src/ingest_bronze.py`) turns each raw file into a long table with lineage columns, fixing Indonesian number formatting (`1.234.567` and `12,5`), and skipping annual totals.
- **Silver** (`src/silver_panel.py`) picks the series the project uses into one monthly panel with a catalog (market, group, kind, unit, label) and runs data tests. The build stops if a test fails.
"""),
        code("""
cat = pl.read_csv(REPORTS/"silver_catalog.csv")
print(f"{cat.height} series in the panel")
cat.filter(pl.col("market")=="Indonesia").select("series_id","group","kind","label","first","last").sort("group")
"""),
        md("""
**Data tests**
- every catalog series has data; one value per series and month
- demand series are non-negative and miss no more than 10% of their months
- the core series reach October 2026
- Indonesia's domestic air total equals the sum of its airports within 1%
"""),
        md("""
## What to keep in mind
- **Domestic tourist trips** come from mobile positioning data and jumped when the method changed after 2019; only recent year-on-year changes are used, never levels against 2019.
- **Ships** cover the 5 main ports only (Pelni-type inter-island ships), not short ferry crossings.
- **Hotels** are star hotels; family stays and budget lodging are not in the data.
- December 2026 data arrive in early February 2027. Until then, the Nataru 2026/27 season can only be forecast; notebook 03 freezes that forecast.

Next: `02_nataru_and_the_economy.ipynb`.
"""),
    ]


def nb_analysis():
    return [
        md("""
# 02 · Is the economy weaker, and did Nataru travel change?

Two questions in order: are households actually under more pressure, and if so, what did that do to travel over Christmas and New Year? Figures come from `src/figures.py`; numbers are recomputed below.
"""),
        code(SETUP + 'S = json.loads((REPORTS/"nataru_summary.json").read_text())'),
        md("## 1. Households: who feels the squeeze"),
        fig("household_finances.png"),
        code("""
hh = pl.read_csv(REPORTS/"household_finances.csv").filter(pl.col("y")>=2017)
hh.select("y", pl.col("id_cci").round(1).alias("confidence, all"), pl.col("id_cci_low").round(1).alias("spending Rp1-2m"),
          pl.col("id_cci_high").round(1).alias("spending >Rp5m"), pl.col("id_cci_jobs_now").round(1).alias("job availability"),
          pl.col("id_saving_share").round(1).alias("% income saved"))
"""),
        md("""
The headline index still reads "optimistic" (above 100), which is why the weakness is easy to miss. Split by spending, it is not even: **lower-income households' confidence is at its lowest since 2020** and the gap to the top group has widened. Job availability has fallen from its 2023 peak, and households save a smaller share of income than before the pandemic, so there is less cushion for discretionary spending such as holidays.
"""),
        md("## 2. Nataru 2025: what changed, mode by mode"),
        fig("nataru_2025_by_mode.png"),
        code("""
t = pl.read_csv(REPORTS/"nataru_by_mode.csv")
t.filter(pl.col("y")==2025).select("mode", pl.col("son_yoy").round(3).alias("Sep-Nov yoy"), pl.col("dec_yoy").round(3).alias("December yoy"),
                                   pl.col("gap").round(3).alias("December minus Sep-Nov"), pl.col("bump").round(3).alias("December peak vs Sep-Nov"))
"""),
        md("""
**People did not stay home; they travelled more cheaply.**
- Domestic flights fell 7% in December 2025, more than in the months before (−4%).
- Intercity trains (+10% on Java, +14% on Sumatra & Sulawesi) and inter-island ships (+37%) grew.
- Domestic tourist trips across all modes still rose (+5%), but much less than in the ordinary months before (+17%): the holiday peak itself was softer.
- Star-hotel occupancy fell, consistent with shorter stays or staying with family.
- Indonesians' trips to Singapore fell 10% in December, while Singaporeans' own trips abroad grew 5%: across the region, the squeeze shows up where incomes are lower.
"""),
        md("## 3. A trend, not a blip"),
        fig("air_share_december.png"),
        fig("modes_monthly_yoy.png"),
        code("""
print("Air share of intercity trips in December:", {k: f"{v:.0%}" for k, v in S["air_share_december"].items() if k not in ("2020","2021")})
p = pl.read_parquet(SILVER/"panel.parquet")
ids = ["id_dom_dep_total","id_rail_longdist_java","id_rail_outside_java","id_sea_dep_5ports","id_trips_domestic"]
y = (p.filter(pl.col("series_id").is_in(ids), pl.col("period").dt.month()<=10).with_columns(pl.col("period").dt.year().alias("y"))
      .group_by("series_id","y").agg(pl.col("value").mean()).pivot(on="y", index="series_id", values="value"))
y.select("series_id", (pl.col("2026")/pl.col("2025")-1).round(3).alias("Jan-Oct 2026 vs 2025"), (pl.col("2026")/pl.col("2019")-1).round(3).alias("vs 2019"))
"""),
        md("""
Flying's share of intercity Nataru trips has fallen from 47% (2018) to 34% (2025), and 2026 so far continues the pattern: flights −5% on 2025 and still a quarter below 2019, while intercity rail and ships keep growing.

## 4. What this does and does not show
- These are **associations**. Air travel is also shaped by the supply side (fleet availability, fare levels, route cuts), and rail capacity has grown. The data cannot separate "people chose the train because money is tight" from "flights were scarcer and dearer".
- What the data do show consistently: in the period when lower-income confidence fell and savings thinned, total trips held up, **the cheapest modes grew and the most expensive shrank**, and the December peak was softer than the months before it.

Next: `03_forecast_nataru_2026.ipynb` forecasts this season, before its data exist.
"""),
    ]


def nb_forecast():
    return [
        md("""
# 03 · Forecasting Nataru 2026/27, before the data exist

The model is small on purpose: year-on-year growth explained by the holidays that moved (Lebaran, Chinese New Year, Idul Adha) and by the job market, with momentum. It is fitted per series, compared against "same month last year", and frozen on 17 December 2026. BPS publishes December in early February 2027; `src/check_forecast.py` scores the forecast then.

Code: `src/features.py`, `src/model.py`.
"""),
        code(SETUP),
        md("## 1. The calendar is the biggest predictable swing"),
        fig("holiday_effects.png"),
        code("""
d = pd.read_csv(REPORTS/"drivers.csv")
d[d.effect.isin(["ramadan","lebaran_post","cny","jobs_index_elasticity"])].pivot(index="label", columns="effect", values="estimate").round(3)
"""),
        md("""
Ramadan's fasting weeks cut travel by 10-14%; the week after Lebaran adds about 20% on planes and trains. Lebaran moves 10-11 days earlier every year, which is why plain "same month last year" forecasts go wrong around it. Nataru itself does not move, so it cancels out in year-on-year growth.

**The economy in the model.** The Bank Indonesia job-availability index (yoy change, lagged one month) has a positive, clearly significant link with hotel occupancy and a positive, weaker link with domestic flights; for trains and ships it is not significant. That matches the story in notebook 02: the job market moves the expensive parts of a holiday, not whether people travel.
"""),
        md("## 2. Is the model better than \"same month last year\"?"),
        fig("backtest.png"),
        code("""
a = pd.read_csv(REPORTS/"backtest_mape.csv").set_index("series_id")
a.assign(best_baseline=a[["seasonal_naive","seasonal_naive_growth"]].min(axis=1)).round(3)
"""),
        md("""
On flights, trains, hotels and international departures the model clearly beats last year's level. On ships, domestic tourist trips and Singapore's mature series it does not, so the frozen forecast uses last year's level there. That rule was set before the forecast was produced.
"""),
        md("## 3. The frozen forecast"),
        fig("forecast_nataru_2026.png"),
        code("""
f = pd.read_csv(REPORTS/"forecast_frozen.csv")
base = f[f.scenario=="Jobs index holds at Nov 2026 level"]
base.pivot(index=["label","method"], columns="period", values="yoy_forecast").round(3)
"""),
        code("""
print("January 2027 by job-market scenario (yoy):")
f[f.period=="2027-01-01"].pivot(index="label", columns="scenario", values="yoy_forecast").round(3)
"""),
        md("""
**Reading it**
- Expected: another Nataru with **fewer flights (about −8% on December 2025)** and **more train travel (+9% Java, +12% Sumatra & Sulawesi)**. The pattern of Nataru 2025 continues.
- Hotels are forecast slightly up (+3%), because the job index recovered somewhat from its 2025 low; the 80% interval still includes a fall.
- The job-market scenarios only move January a little: December already uses the published November index.

## 4. How it will be checked
`python src/check_forecast.py` reads the new BPS release, compares December 2026 and January 2027 with the frozen numbers, and reports which actuals fell inside the 80% intervals. The forecast file is committed with its date, so the check is honest.

**Summary**
1. Households are under more pressure, unevenly: lower-income confidence and savings are down.
2. Nataru travel did not collapse; it moved to cheaper modes, with fewer flights, more trains and ships, and less spent on hotels.
3. For forecasting, the moving holidays matter more than anything else; the economy shows up in the expensive parts of the trip.
"""),
    ]


def build(name, cells):
    nb = nbf.v4.new_notebook(); nb.cells = cells
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    ExecutePreprocessor(timeout=900, kernel_name="python3").preprocess(nb, {"metadata": {"path": str(NB)}})
    nbf.write(nb, NB / name)
    print("[ok]", name)


if __name__ == "__main__":
    NB.mkdir(exist_ok=True)
    todo = {"01_data.ipynb": nb_data, "02_nataru_and_the_economy.ipynb": nb_analysis, "03_forecast_nataru_2026.ipynb": nb_forecast}
    for n, f in todo.items():
        if len(sys.argv) == 1 or any(a in n for a in sys.argv[1:]):
            build(n, f())
