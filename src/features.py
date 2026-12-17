"""Gold: monthly calendar and driver features, 2016-01 .. 2027-12.

Moving-holiday regressors are the share of a holiday travel window that falls in each month,
so a month that holds the whole window scores 1 and a split window is shared out by days:

    ramadan       Idul Fitri -30 .. -11 days  (fasting month: leisure travel drops)
    lebaran_pre   Idul Fitri -10 .. -1 days   (mudik: people travel home)
    lebaran_post  Idul Fitri  0 .. +10 days   (arus balik: people travel back)
    cny           Chinese New Year -7 .. +7 days
    adha          Idul Adha -3 .. +3 days      (long weekend, Hajj season)

Christmas / New Year and school holidays fall in the same months every year, so month dummies
absorb them.

Fuel cost driver: Brent crude converted to each market's currency (IDR, SGD, USD), in logs.
Airlines pass fuel through fares and surcharges with a lag, so models use it lagged one month.

Run:  python src/features.py
"""
from datetime import date, timedelta

import numpy as np
import polars as pl

from config import CHINESE_NEW_YEAR, COVID_END, COVID_START, GOLD, IDUL_ADHA, IDUL_FITRI, SILVER

START, END = date(2016, 1, 1), date(2027, 12, 1)


def window_share(holidays: dict, lo: int, hi: int) -> pl.DataFrame:
    """Share of the window [holiday+lo, holiday+hi] (inclusive) falling in each month."""
    rows = []
    for d in holidays.values():
        days = [d + timedelta(days=k) for k in range(lo, hi + 1)]
        for x in days:
            rows.append((date(x.year, x.month, 1), 1 / len(days)))
    return pl.DataFrame(rows, schema=["period", "share"], orient="row").group_by("period").agg(pl.col("share").sum())


def calendar() -> pl.DataFrame:
    months = pl.date_range(START, END, "1mo", eager=True).alias("period").to_frame()
    cal = months
    for name, hol, lo, hi in [("ramadan", IDUL_FITRI, -30, -11), ("lebaran_pre", IDUL_FITRI, -10, -1), ("lebaran_post", IDUL_FITRI, 0, 10),
                              ("cny", CHINESE_NEW_YEAR, -7, 7), ("adha", IDUL_ADHA, -3, 3)]:
        cal = cal.join(window_share(hol, lo, hi).rename({"share": name}), on="period", how="left")
    cal = cal.fill_null(0.0).with_columns(
        pl.col("period").dt.month().alias("month"),
        pl.col("period").dt.month_end().dt.day().alias("days_in_month"),
        ((pl.col("period") >= pl.lit(COVID_START + "-01").str.to_date())
         & (pl.col("period") <= pl.lit(COVID_END + "-01").str.to_date())).alias("covid"),
        (pl.col("period") > pl.lit(COVID_END + "-01").str.to_date()).cast(pl.Int8).alias("post_covid"),
    )
    # time index in years since 2016, and years since post-COVID reopening
    cal = cal.with_columns(
        ((pl.col("period").dt.year() - 2016) + (pl.col("month") - 1) / 12).alias("t"),
    ).with_columns(
        (pl.col("post_covid") * (pl.col("t") - 7.0)).alias("t_post"),      # 2023-01 = t 7.0
    )
    return cal


def drivers(panel: pl.DataFrame) -> pl.DataFrame:
    w = (panel.filter(pl.col("series_id").is_in(["gl_brent", "id_usdidr", "sg_usdsgd", "us_cpi_all", "sg_cpi_all",
                                                 "sg_cpi_airfares", "us_cpi_airfare", "us_sentiment"]))
              .pivot(on="series_id", index="period", values="value").sort("period"))
    w = w.with_columns(
        (pl.col("gl_brent").log()).alias("ln_fuel_usd"),
        ((pl.col("gl_brent") * pl.col("id_usdidr")).log()).alias("ln_fuel_idr"),
        ((pl.col("gl_brent") * pl.col("sg_usdsgd")).log()).alias("ln_fuel_sgd"),
        ((pl.col("sg_cpi_airfares") / pl.col("sg_cpi_all")).log()).alias("ln_real_fare_sg"),
        ((pl.col("us_cpi_airfare") / pl.col("us_cpi_all")).log()).alias("ln_real_fare_us"),
    )
    return w.select("period", "gl_brent", "id_usdidr", "sg_usdsgd", "us_sentiment",
                    "ln_fuel_usd", "ln_fuel_idr", "ln_fuel_sgd", "ln_real_fare_sg", "ln_real_fare_us")


if __name__ == "__main__":
    GOLD.mkdir(parents=True, exist_ok=True)
    panel = pl.read_parquet(SILVER / "panel.parquet")
    cal = calendar()
    feat = cal.join(drivers(panel), on="period", how="left").sort("period")
    # tests
    leb = cal.select(pl.col("lebaran_pre").sum(), pl.col("lebaran_post").sum(), pl.col("cny").sum()).row(0)
    assert abs(leb[0] - len(IDUL_FITRI)) < 1e-9 and abs(leb[1] - len(IDUL_FITRI)) < 1e-9, "Lebaran windows must sum to 1 per year"
    assert feat.select(pl.col("period").n_unique()).item() == feat.height
    feat.write_parquet(GOLD / "features.parquet")
    print(feat.filter(pl.col("period").dt.year().is_in([2026, 2027])).select(
        "period", "ramadan", "lebaran_pre", "lebaran_post", "cny", "adha", "gl_brent", "ln_fuel_idr").head(16))
    print("[ok] features", feat.shape)
