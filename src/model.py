"""Nataru demand models: holiday effects, link to household economic conditions, backtest and the
frozen Nataru 2026/27 forecast.

Year-on-year growth model, one per demand series (statsmodels SARIMAX, AR(1) errors, no constant):

    g_t = ln(y_t / days_t) - ln(y_{t-12} / days_{t-12})              year-on-year log growth
    g_t = sum_h b_h * (h_t - h_{t-12})                              moving holidays (shift vs last year)
          + b_econ * (ln J_{t-1} - ln J_{t-13})                     Bank Indonesia job availability index
          + AR(1) error

Why growth and not levels: fixed seasonality (Christmas, New Year, school holidays) cancels out,
the post-COVID recovery shows up as persistent growth rather than a trend to extrapolate, and the
only calendar terms left are the holidays that moved (Lebaran 10-11 days earlier each year,
Chinese New Year between late January and mid February). Months whose own value or the value a
year earlier falls in COVID (2020-03 .. 2023-12 comparisons) are set to missing.

The forecast is y_t = y_{t-12} * exp(g_hat_t): "same month last year, adjusted for holiday shifts,
the job market and momentum". Baselines: the same month last year, and that times the last three
months' growth. The AR(1) without constant was chosen on the backtest (MAPE) against an AR(1) with
constant and an ARIMA(0,1,1).

Outputs
  reports/drivers.csv          holiday shift effects (%) and job-index elasticity, 90% intervals
  reports/backtest.csv, backtest_mape.csv   rolling-origin accuracy vs baselines
  reports/forecast_frozen.csv  Nov 2026 - Jan 2027, three job-index scenarios, 80% intervals
Run:  python src/model.py
"""
import json
import warnings

import numpy as np
import pandas as pd
import polars as pl
from statsmodels.tsa.statespace.sarimax import SARIMAX

from config import FORECAST_MADE_ON, FORECAST_ORIGIN, GOLD, REPORTS, SILVER

warnings.filterwarnings("ignore")

SERIES = {
    # series_id: economic driver (yoy change in log, lagged one month) or None
    "id_dom_dep_total": "id_cci_jobs_now",
    "id_rail_longdist_java": "id_cci_jobs_now",
    "id_rail_outside_java": "id_cci_jobs_now",
    "id_sea_dep_5ports": "id_cci_jobs_now",
    "id_trips_domestic": "id_cci_jobs_now",
    "id_hotel_occ": "id_cci_jobs_now",
    "id_intl_dep_total": "id_cci_jobs_now",
    "sg_visitors_air_id": "id_cci_jobs_now",
    "sg_outbound_air": None,
    "sg_changi_pax": None,
}
HOLIDAYS = ["ramadan", "lebaran_pre", "lebaran_post", "cny", "adha"]
HOLIDAYS_BY_MARKET = {"us": []}
# Bank Indonesia job availability index (current conditions). November 2026 is published, so the
# December forecast uses an actual value; only January depends on the December scenario.
SCENARIOS = {"Jobs index recovers to 108": 108.0, "Jobs index holds at Nov 2026 level": None,
             "Jobs index falls to 99": 99.0}
HORIZON = 3     # Nov 2026, Dec 2026, Jan 2027: the Nataru season
EXCLUDE_FROM, EXCLUDE_TO = "2020-03-01", "2023-12-01"   # growth vs a COVID month is not demand


def load():
    panel = pl.read_parquet(SILVER / "panel.parquet").to_pandas()
    feat = pl.read_parquet(GOLD / "features.parquet").to_pandas().set_index("period")
    feat.index = pd.to_datetime(feat.index)
    econ = panel[panel.series_id.str.startswith("id_cci")].pivot(index="period", columns="series_id", values="value")
    econ.index = pd.to_datetime(econ.index)
    feat = feat.join(econ)
    meta = (pl.read_parquet(SILVER / "panel.parquet").select("series_id", "label", "market", "group").unique()
              .to_pandas().set_index("series_id"))
    return panel, feat, meta


def frame(panel, feat, sid, driver):
    hols = HOLIDAYS_BY_MARKET.get(sid.split("_")[0], HOLIDAYS)
    y = panel[panel.series_id == sid].set_index("period")["value"]
    y.index = pd.to_datetime(y.index)
    df = feat.copy()
    df["y"] = y
    df["ln_d"] = np.log(df["y"] / df["days_in_month"])
    df["g"] = df["ln_d"] - df["ln_d"].shift(12)
    df.loc[EXCLUDE_FROM:EXCLUDE_TO, "g"] = np.nan
    X = pd.DataFrame(index=df.index)
    for h in hols:
        X["d_" + h] = df[h] - df[h].shift(12)
    if driver:
        ln = np.log(df[driver])
        X["d_econ"] = ln.shift(1) - ln.shift(13)
    return df, X


ORDER, TREND = (1, 0, 0), "n"   # growth reverts to zero (= same month last year) with momentum; chosen on the backtest


def fit(g, X):
    ok = g.notna() & X.notna().all(axis=1)
    first = ok.idxmax()
    g, X = g.loc[first:], X.loc[first:]
    g = g.where(X.notna().all(axis=1))
    return SARIMAX(g, exog=X.fillna(0), order=ORDER, trend=TREND).fit(disp=False, maxiter=300)


def future_driver(feat, driver, origin, horizon, level):
    """Driver path: actual where published, then the scenario level (or the last value)."""
    hist = feat[driver].dropna()
    months = pd.date_range(hist.index[-1] + pd.offsets.MonthBegin(1), horizon[-1], freq="MS")
    fut = pd.Series(level if level is not None else hist.iloc[-1], index=months, dtype=float)
    return np.log(pd.concat([hist, fut]))


def main():
    panel, feat, meta = load()
    origin = pd.Timestamp(FORECAST_ORIGIN + "-01")
    horizon = pd.date_range(origin + pd.offsets.MonthBegin(1), periods=HORIZON, freq="MS")
    drivers, back, fc_rows, fit_rows = [], [], [], []

    for sid, driver in SERIES.items():
        df, X = frame(panel, feat, sid, driver)
        res = fit(df.loc[:origin, "g"], X.loc[:origin])
        ci = res.conf_int(alpha=0.10)
        for name in [c for c in X.columns]:
            b, lo, hi = res.params[name], ci.loc[name, 0], ci.loc[name, 1]
            eff = name[2:]
            tf = (lambda v: v) if eff == "econ" else np.expm1
            drivers.append({"series_id": sid, "effect": "jobs_index_elasticity" if eff == "econ" else eff,
                            "estimate": tf(b), "lo90": tf(lo), "hi90": tf(hi), "p_value": res.pvalues[name]})
        drivers.append({"series_id": sid, "effect": "n_obs", "estimate": int(np.isfinite(res.model.endog).sum()),
                        "lo90": np.nan, "hi90": np.nan, "p_value": np.nan})
        fv = res.fittedvalues
        for p in df.loc[:origin].index:
            if p in fv.index and np.isfinite(df.loc[p, "g"]):
                fit_rows.append({"series_id": sid, "period": p, "growth": df.loc[p, "g"], "fitted_growth": fv[p]})

        # ---------------- backtest: origins Jun 2025 .. May 2026, horizons 1..5
        for o in pd.date_range(origin - pd.DateOffset(months=16), origin - pd.DateOffset(months=5), freq="MS"):
            try:
                r = fit(df.loc[:o, "g"], X.loc[:o])
            except Exception:
                continue
            fut = pd.date_range(o + pd.offsets.MonthBegin(1), periods=5, freq="MS")
            Xf = X.loc[fut].copy()
            if driver:   # driver known up to the origin month, held flat after it
                lnd = np.log(df[driver]).copy(); lnd.loc[fut] = lnd.loc[o]
                Xf["d_econ"] = (lnd.shift(1) - lnd.shift(13)).loc[fut]
            g_hat = r.get_forecast(steps=5, exog=Xf.fillna(0)).predicted_mean.values
            base = df["y"].shift(12).loc[fut].values
            dd = df["days_in_month"].loc[fut].values / df["days_in_month"].shift(12).loc[fut].values
            pred = base * dd * np.exp(g_hat)
            g3 = np.exp(df["g"].loc[:o].iloc[-3:].mean())
            act = df["y"].loc[fut].values
            for h in range(5):
                if np.isfinite(act[h]) and np.isfinite(base[h]):
                    back.append({"series_id": sid, "origin": o, "h": h + 1, "period": fut[h], "actual": act[h],
                                 "model": pred[h], "seasonal_naive": base[h], "seasonal_naive_growth": base[h] * g3})

        # ---------------- frozen forecast, three jobs-index scenarios
        for scen, level in SCENARIOS.items():
            Xf = X.reindex(horizon).copy()
            if driver:
                lnd = future_driver(feat, driver, origin, horizon, level)
                Xf["d_econ"] = (lnd.shift(1) - lnd.shift(13)).reindex(horizon).values
            f = res.get_forecast(steps=HORIZON, exog=Xf.fillna(0))
            g_hat = f.predicted_mean.values; ci80 = f.conf_int(alpha=0.20).values
            base = df["y"].shift(12).reindex(horizon).values
            dd = feat.loc[horizon, "days_in_month"].values / df["days_in_month"].shift(12).reindex(horizon).values
            for i, d in enumerate(horizon):
                fc_rows.append({"series_id": sid, "label": meta.loc[sid, "label"], "market": meta.loc[sid, "market"],
                                "scenario": scen, "period": d.date(), "forecast": base[i] * dd[i] * np.exp(g_hat[i]),
                                "lo80": base[i] * dd[i] * np.exp(ci80[i, 0]), "hi80": base[i] * dd[i] * np.exp(ci80[i, 1]),
                                "yoy_forecast": np.exp(g_hat[i]) * dd[i] - 1, "same_month_last_year": base[i],
                                "made_on": FORECAST_MADE_ON, "origin": FORECAST_ORIGIN})
        p = res.params.to_dict()
        hs = " ".join(f"{h} {np.expm1(p['d_' + h]):+.0%}" for h in HOLIDAYS if "d_" + h in p)
        ec = f"jobs {p['d_econ']:+.2f} (p={res.pvalues['d_econ']:.2f})" if "d_econ" in p else "no econ driver"
        print(f"[ok] {sid:22s} n={int(np.isfinite(res.model.endog).sum()):3d} {ec}  {hs}")

    pd.DataFrame(drivers).merge(meta, left_on="series_id", right_index=True).to_csv(REPORTS / "drivers.csv", index=False)
    b = pd.DataFrame(back); b.to_csv(REPORTS / "backtest.csv", index=False)
    acc = (b.assign(**{k: (b[k] - b["actual"]).abs() / b["actual"] for k in ["model", "seasonal_naive", "seasonal_naive_growth"]})
             .groupby("series_id")[["model", "seasonal_naive", "seasonal_naive_growth"]].mean())
    acc.to_csv(REPORTS / "backtest_mape.csv")
    print("\nBacktest MAPE (12 origins x 5 horizons):\n", acc.round(3), "\nmean:\n", acc.mean().round(3))
    # Champion rule, fixed before the forecast is read: where the model did not beat the best
    # baseline on the backtest, the frozen forecast uses that baseline (no scenario sensitivity),
    # with an 80% interval from the baseline's own backtest errors.
    fc = pd.DataFrame(fc_rows)
    base_name = acc[["seasonal_naive", "seasonal_naive_growth"]].idxmin(axis=1)
    use_model = acc["model"] <= acc[["seasonal_naive", "seasonal_naive_growth"]].min(axis=1)
    out = []
    for sid, g in fc.groupby("series_id", sort=False):
        if use_model[sid]:
            out.append(g.assign(method="model"))
            continue
        bn = base_name[sid]
        e = b[b.series_id == sid]
        pe = np.log(e[bn] / e["actual"])
        q10, q90 = np.quantile(pe, [0.10, 0.90])
        df_, _ = frame(*load()[:2], sid, SERIES[sid])
        g3 = np.exp(df_["g"].loc[:origin].iloc[-3:].mean()) if bn == "seasonal_naive_growth" else 1.0
        g = g.copy()
        g["forecast"] = g["same_month_last_year"] * g3
        g["lo80"] = g["forecast"] / np.exp(q90)
        g["hi80"] = g["forecast"] / np.exp(q10)
        g["yoy_forecast"] = g["forecast"] / g["same_month_last_year"] - 1
        out.append(g.assign(method=bn))
    fc = pd.concat(out)
    fc.to_csv(REPORTS / "forecast_frozen.csv", index=False)
    print("\nChampion per series:", {k: ("model" if v else base_name[k]) for k, v in use_model.items()})
    pd.DataFrame(fit_rows).to_csv(REPORTS / "fitted_growth.csv", index=False)
    (REPORTS / "forecast_meta.json").write_text(json.dumps({
        "made_on": FORECAST_MADE_ON, "origin": FORECAST_ORIGIN,
        "jobs_index_last": {"period": str(feat["id_cci_jobs_now"].dropna().index[-1].date()),
                            "value": float(feat["id_cci_jobs_now"].dropna().iloc[-1])},
        "scenarios": SCENARIOS}, indent=2))


if __name__ == "__main__":
    main()
