"""Score the frozen Nataru 2026/27 forecast once the actuals are published.

Re-run the pipeline after downloading the new BPS / SingStat releases, then:
    python src/check_forecast.py
Reports each forecast month that now has an actual: error, and whether it fell inside the 80%
interval. Writes reports/forecast_check.csv.
"""
import pandas as pd
import polars as pl

from config import REPORTS, SILVER

f = pd.read_csv(REPORTS / "forecast_frozen.csv", parse_dates=["period"])
f = f[f.scenario == "Jobs index holds at Nov 2026 level"]
act = pl.read_parquet(SILVER / "panel.parquet").select("series_id", "period", "value").to_pandas()
act["period"] = pd.to_datetime(act["period"])
m = f.merge(act, on=["series_id", "period"], how="left").rename(columns={"value": "actual"})
m = m.dropna(subset=["actual"])
if m.empty:
    print("No actuals yet for the forecast months. December 2026 arrives in early February 2027.")
else:
    m["error_pct"] = m["forecast"] / m["actual"] - 1
    m["inside_80"] = (m["actual"] >= m["lo80"]) & (m["actual"] <= m["hi80"])
    m["actual_yoy"] = m["actual"] / m["same_month_last_year"] - 1
    cols = ["label", "period", "method", "forecast", "actual", "error_pct", "yoy_forecast", "actual_yoy", "inside_80"]
    m[cols].to_csv(REPORTS / "forecast_check.csv", index=False)
    print(m[cols].round(3).to_string(index=False))
    print(f"\nInside the 80% interval: {m['inside_80'].mean():.0%} of {len(m)} checks; "
          f"mean absolute error {m['error_pct'].abs().mean():.1%}")
