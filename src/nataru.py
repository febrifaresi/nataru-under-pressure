"""Nataru analysis: what happened to Christmas / New Year travel, by mode, and to household finances.

Nataru season = December (the peak) plus early January. Monthly data, so the measures are:

  dec_yoy    December vs December a year earlier (average daily volume)
  son_yoy    September-November vs the same months a year earlier: the "ordinary" months just before
  gap        dec_yoy - son_yoy: did the holiday month do better or worse than ordinary months?
  bump       December vs that year's September-November average: the size of the holiday peak
  air_share  domestic air departures as a share of air + intercity rail + inter-island ships

Outputs: reports/nataru_by_mode.csv, reports/household_finances.csv, reports/mode_share.csv,
         reports/nataru_summary.json
Run:  python src/nataru.py
"""
import json

import polars as pl

from config import REPORTS, SILVER

MODES = {
    "id_dom_dep_total": "Domestic flights",
    "id_rail_longdist_java": "Intercity rail, Java",
    "id_rail_outside_java": "Rail, Sumatra & Sulawesi",
    "id_sea_dep_5ports": "Inter-island ships",
    "id_trips_domestic": "Domestic tourist trips (all modes)",
    "id_hotel_occ": "Star-hotel occupancy",
    "id_intl_dep_total": "International departures",
    "id_outbound_air": "Indonesians flying abroad",
    "id_rail_commuter_jkt": "Jakarta commuter rail (everyday)",
    "sg_outbound_air": "Singaporeans flying abroad",
    "sg_visitors_air_id": "Indonesians flying to Singapore",
}
SEASONS = [2018, 2019, 2023, 2024, 2025]   # December of these years; 2020-2022 are COVID
INCOME = {"id_cci_low": "Rp1-2m", "id_cci_lowmid": "Rp2.1-3m", "id_cci_mid": "Rp3.1-4m",
          "id_cci_uppermid": "Rp4.1-5m", "id_cci_high": ">Rp5m"}


def daily(panel):
    return panel.with_columns(
        pl.col("period").dt.year().alias("y"), pl.col("period").dt.month().alias("m"),
        (pl.col("value") / pl.when(pl.col("kind") == "occupancy").then(1)
         .otherwise(pl.col("period").dt.month_end().dt.day())).alias("v"))


def by_mode(panel):
    d = daily(panel.filter(pl.col("series_id").is_in(list(MODES))))
    son = d.filter(pl.col("m").is_in([9, 10, 11])).group_by("series_id", "y").agg(pl.col("v").mean().alias("son"),
                                                                                 pl.len().alias("n_son"))
    dec = d.filter(pl.col("m") == 12).select("series_id", "y", pl.col("v").alias("dec"))
    t = (son.filter(pl.col("n_son") == 3).join(dec, on=["series_id", "y"], how="left").sort("series_id", "y")
           .with_columns(
               (pl.col("dec") / pl.col("son") - 1).alias("bump"),
               (pl.col("dec") / pl.col("dec").shift(1).over("series_id") - 1).alias("dec_yoy"),
               (pl.col("son") / pl.col("son").shift(1).over("series_id") - 1).alias("son_yoy"))
           .with_columns((pl.col("dec_yoy") - pl.col("son_yoy")).alias("gap"))
           .with_columns(pl.col("series_id").replace_strict(MODES).alias("mode")))
    return t.filter(pl.col("y").is_in(SEASONS + [2026])).select("series_id", "mode", "y", "son", "dec", "bump",
                                                                   "son_yoy", "dec_yoy", "gap")


def mode_share(panel):
    ids = ["id_dom_dep_total", "id_rail_longdist_java", "id_rail_outside_java", "id_sea_dep_5ports"]
    w = (panel.filter(pl.col("series_id").is_in(ids)).pivot(on="series_id", index="period", values="value")
              .drop_nulls().sort("period"))
    return w.with_columns((pl.col("id_dom_dep_total") / pl.sum_horizontal(ids)).alias("air_share"),
                          pl.sum_horizontal(ids).alias("intercity_total"))


def household(panel):
    ids = ["id_cci", "id_cci_income_now", "id_cci_jobs_now", "id_saving_share"] + list(INCOME)
    d = panel.filter(pl.col("series_id").is_in(ids)).with_columns(pl.col("period").dt.year().alias("y"),
                                                                  pl.col("period").dt.month().alias("m"))
    return (d.filter(pl.col("m").is_in([9, 10, 11])).group_by("series_id", "y").agg(pl.col("value").mean())
              .pivot(on="series_id", index="y", values="value").sort("y"))


if __name__ == "__main__":
    panel = pl.read_parquet(SILVER / "panel.parquet")
    t = by_mode(panel)
    t.write_csv(REPORTS / "nataru_by_mode.csv")
    ms = mode_share(panel)
    ms.write_csv(REPORTS / "mode_share.csv")
    hh = household(panel)
    hh.write_csv(REPORTS / "household_finances.csv")

    last = t.filter(pl.col("y") == 2025)
    dec_air = ms.filter(pl.col("period").dt.month() == 12).select(pl.col("period").dt.year().alias("y"), "air_share")
    summary = {
        "nataru_2025_dec_yoy": {r["series_id"]: r["dec_yoy"] for r in last.iter_rows(named=True)},
        "nataru_2025_gap": {r["series_id"]: r["gap"] for r in last.iter_rows(named=True)},
        "air_share_december": {int(r["y"]): r["air_share"] for r in dec_air.iter_rows(named=True)},
        "cci_low_son": {int(r["y"]): r["id_cci_low"] for r in hh.iter_rows(named=True)},
        "cci_high_son": {int(r["y"]): r["id_cci_high"] for r in hh.iter_rows(named=True)},
        "saving_share_son": {int(r["y"]): r["id_saving_share"] for r in hh.iter_rows(named=True)},
    }
    (REPORTS / "nataru_summary.json").write_text(json.dumps(summary, indent=2, default=float))
    with pl.Config(tbl_rows=80, tbl_cols=12, tbl_width_chars=200):
        print(t.filter(pl.col("y") == 2025).select("mode", "son_yoy", "dec_yoy", "gap", "bump").with_columns(pl.col(pl.Float64).round(3)))
        print(dec_air.with_columns(pl.col("air_share").round(3)))
        print(hh.select("y", "id_cci", "id_cci_low", "id_cci_high", "id_cci_jobs_now", "id_saving_share").with_columns(pl.col(pl.Float64).round(1)))
