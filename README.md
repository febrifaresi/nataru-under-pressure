# Nataru Under Pressure

Does a weaker economy stop people in Southeast Asia from travelling at Christmas and New Year (*Natal dan Tahun Baru*, **Nataru**), or do they travel differently?

An end-to-end data science project across **every public transport mode**, not one airline: flights, trains, ships, domestic tourist trips and hotels in Indonesia, compared with Singapore, linked to how households say they are doing, plus a forecast for Nataru 2026/27 **frozen before any of its data exist**.

**Live dashboard:** https://nataru-under-pressure.streamlit.app

**Deck:** [`deck/Nataru Under Pressure.pdf`](deck/Nataru%20Under%20Pressure.pdf)

> Status: **complete**. Pipeline, analysis, forecast, notebooks, dashboard and deck are done. The frozen forecast is scored in early February 2027, when BPS publishes December.

**Start here:** the three notebooks in [`notebooks/`](notebooks/): `01_data`, `02_nataru_and_the_economy`, `03_forecast_nataru_2026`.

## Key findings

1. **The squeeze is uneven.** Bank Indonesia's consumer confidence still reads "optimistic" overall (119), but households spending Rp1-2m a month are at **108, their lowest since 2020**, while the top group is at 123. Households save about 16% of income, against 19-20% before COVID.
2. **Nataru travel did not collapse; it got cheaper.** December 2025 vs December 2024: domestic flights **−7%**, intercity rail on Java **+10%**, rail on Sumatra & Sulawesi **+14%**, inter-island ships **+37%**, domestic tourist trips across all modes **+5%**, star-hotel occupancy **−3%**.
3. **A trend, not a blip.** Flying's share of intercity Nataru trips fell from **47% (2018) to 34% (2025)**. January-October 2026 continues it: flights −5% on 2025 (and still −26% on 2019), intercity rail +9%, ships +19%.
4. **The holiday peak itself softened.** Domestic tourist trips grew 17% in September-November 2025 but only 5% in December: people still went, but Nataru added less on top of ordinary months than before.
5. **Across the region, lower incomes feel it first.** Indonesians' December trips to Singapore fell 10%; Singaporeans' own trips abroad rose 5%.
6. **Forecast for Nataru 2026/27 (frozen 17 Dec 2026):** December domestic flights **−8%**, intercity rail **+9%** (Java) and **+12%** (Sumatra & Sulawesi), hotel occupancy +3%, with 80% intervals. To be scored when BPS publishes December in early February 2027.

![By mode](reports/figures/nataru_2025_by_mode.png)
![Air share](reports/figures/air_share_december.png)
![Households](reports/figures/household_finances.png)
![Forecast](reports/figures/forecast_nataru_2026.png)

## What it does not show
These are associations, not causes. Air travel also depends on the supply side (fleet, fares, routes), and rail capacity has grown. What the data show consistently is that, while lower-income confidence and savings fell, total trips held up, the cheapest modes grew, the most expensive shrank and hotel stays thinned.

## Method
| Step | Choice |
|---|---|
| Nataru measures | December vs December a year earlier (average daily volume); September-November as the "ordinary months" benchmark; December peak vs September-November; flying's share of intercity trips |
| Household side | Bank Indonesia Consumer Survey: confidence by spending group, job availability, current income, share of income saved |
| Forecast model | year-on-year growth per series, AR(1) errors: moving holidays vs last year (Ramadan, Lebaran, Chinese New Year, Idul Adha) and the job-availability index (lagged one month). COVID comparisons excluded |
| Evaluation | 12 rolling origins, 1-5 months ahead, vs "same month last year". Mean error 8.4% vs 8.8-9.3%; the model wins clearly on flights, rail, hotels and international departures |
| Frozen forecast | Nov 2026 - Jan 2027, three job-market scenarios. Where the model did not beat last year's level in the backtest, the forecast uses last year's level (rule fixed in advance). `src/check_forecast.py` scores it once actuals arrive |

## Data
| Source | Series | Coverage |
|---|---|---|
| BPS | air passengers by main airport (domestic, international); rail by segment; inter-island ships (5 main ports); domestic tourist trips by province; star-hotel occupancy; Indonesians' trips abroad; foreign visitors by passport | 2015/2017 – Oct 2026 |
| Bank Indonesia | Consumer Survey data series | 2012 – Nov 2026 |
| SingStat | Changi traffic, Singapore residents' departures, visitor arrivals by country, CPI airfares | 2010 – Oct 2026 |
| FRED, TSA | oil, exchange rates, US comparison (used in an earlier iteration; kept in the raw layer) | to Dec 2026 |

All sources are public. BPS tables were read from the rendered table pages, SingStat through its public table API, Bank Indonesia from its published workbook; raw files stay local (`data/` is git-ignored).

## Project structure
```
data/        local only: raw downloads, bronze, silver, gold
src/         ingest_bronze, silver_panel (tests), features, model, nataru, figures,
             export_dashboard_data, check_forecast, build_notebooks, run_all
notebooks/   01-03, executed
reports/     tables, frozen forecast, figures
dashboard/   Streamlit app + small exported data
```

## How to run
Put the raw files in `data/raw/` (see `notebooks/01_data.ipynb` for sources), then:
```bash
pip install -r requirements.txt
python src/run_all.py
python src/build_notebooks.py
streamlit run dashboard/app.py
python src/check_forecast.py     # after the December 2026 data are published
```

## Attribution
Data: BPS-Statistics Indonesia, Bank Indonesia, SingStat, U.S. BTS/TSA, FRED (all public). Not affiliated with any airline, rail or shipping operator.
