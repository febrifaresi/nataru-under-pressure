"""Export the small tables the Streamlit dashboard reads -> dashboard/data/
Run after the pipeline:  python src/export_dashboard_data.py
"""
import json
import shutil

import polars as pl

from config import REPORTS, ROOT, SILVER

OUT = ROOT / "dashboard" / "data"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    p = pl.read_parquet(SILVER / "panel.parquet").filter(pl.col("period") >= pl.date(2017, 1, 1))
    keep = p.filter(pl.col("kind").is_in(["demand", "occupancy"]) | pl.col("series_id").str.starts_with("id_cci")
                    | pl.col("series_id").str.starts_with("id_saving"))
    keep = keep.filter(pl.col("market").is_in(["Indonesia", "Singapore"]))
    keep.write_parquet(OUT / "panel.parquet")
    for f in ["nataru_by_mode", "mode_share", "household_finances", "forecast_frozen", "drivers", "backtest_mape"]:
        pl.read_csv(REPORTS / f"{f}.csv").write_parquet(OUT / f"{f}.parquet")
    for f in ["nataru_summary.json", "forecast_meta.json"]:
        shutil.copy(REPORTS / f, OUT / f)
    for x in sorted(OUT.iterdir()):
        print(f"{x.name:28s} {x.stat().st_size/1e3:8.1f} KB")
