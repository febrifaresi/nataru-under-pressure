"""Silver: one tidy monthly panel of every series the project uses, with metadata and tests.

    bronze/*.parquet -> silver/panel.parquet   (series_id, market, group, kind, unit, source, period, value)
                     -> silver/tsa_daily.parquet
                     -> reports/silver_catalog.csv

`kind`: demand (passengers, trips, visitors), price (fares, CPI), macro (sentiment, oil, FX, jobs),
occupancy. Demand series are what the models explain; the rest are drivers.

Run:  python src/silver_panel.py
"""
import polars as pl

from config import BRONZE, REPORTS, SILVER

# ---------------------------------------------------------------- series catalog
BPS = [
    # series_id, table, row_label, measure, market, group, kind, unit, label
    ("id_dom_dep_total", "bps_domestic", "TOTAL", "Keberangkatan", "Indonesia", "Domestic air", "demand", "passengers", "Domestic departures, all airports"),
    ("id_dom_dep_cgk", "bps_domestic", "Soekarno Hatta-Jakarta", "Keberangkatan", "Indonesia", "Domestic air", "demand", "passengers", "Domestic departures, Jakarta CGK"),
    ("id_dom_dep_sub", "bps_domestic", "Juanda-Surabaya", "Keberangkatan", "Indonesia", "Domestic air", "demand", "passengers", "Domestic departures, Surabaya SUB"),
    ("id_dom_dep_dps", "bps_domestic", "Ngurah Rai-Bali", "Keberangkatan", "Indonesia", "Domestic air", "demand", "passengers", "Domestic departures, Bali DPS"),
    ("id_dom_dep_upg", "bps_domestic", "Hasanudin-Makassar", "Keberangkatan", "Indonesia", "Domestic air", "demand", "passengers", "Domestic departures, Makassar UPG"),
    ("id_dom_dep_kno", "bps_domestic", "Kualanamu-Medan", "Keberangkatan", "Indonesia", "Domestic air", "demand", "passengers", "Domestic departures, Medan KNO"),
    ("id_intl_dep_total", "bps_international", "TOTAL", "Keberangkatan", "Indonesia", "International air", "demand", "passengers", "International departures, 4 main airports + others"),
    ("id_intl_arr_total", "bps_international", "TOTAL", "Kedatangan", "Indonesia", "International air", "demand", "passengers", "International arrivals"),
    ("id_intl_dep_cgk", "bps_international", "Soekarno Hatta-Jakarta", "Keberangkatan", "Indonesia", "International air", "demand", "passengers", "International departures, Jakarta CGK"),
    ("id_intl_dep_dps", "bps_international", "Ngurah Rai-Bali", "Keberangkatan", "Indonesia", "International air", "demand", "passengers", "International departures, Bali DPS"),
    ("id_outbound_air", "bps_wisnas_outbound", "A. Pintu Udara", None, "Indonesia", "Outbound residents", "demand", "trips", "Indonesian residents' trips abroad by air"),
    ("id_inbound_total", "bps_wisman_passport", "GRAND TOTAL", None, "Indonesia", "Inbound visitors", "demand", "visits", "Foreign visitor arrivals, all passports"),
    ("id_inbound_sg", "bps_wisman_passport", "Singapore", None, "Indonesia", "Inbound visitors", "demand", "visits", "Visitors from Singapore"),
    ("id_inbound_my", "bps_wisman_passport", "Malaysia", None, "Indonesia", "Inbound visitors", "demand", "visits", "Visitors from Malaysia"),
    ("id_inbound_cn", "bps_wisman_passport", "Republik Rakyat Tiongkok", None, "Indonesia", "Inbound visitors", "demand", "visits", "Visitors from China"),
    ("id_inbound_au", "bps_wisman_passport", "Australia", None, "Indonesia", "Inbound visitors", "demand", "visits", "Visitors from Australia"),
    ("id_inbound_mideast", "bps_wisman_passport", "TOTAL MIDDLE EAST", None, "Indonesia", "Inbound visitors", "demand", "visits", "Visitors from the Middle East"),
    ("id_hotel_occ", "bps_hotel_occupancy", "INDONESIA", None, "Indonesia", "Hotels", "occupancy", "percent", "Star-hotel room occupancy, national"),
    ("id_hotel_occ_bali", "bps_hotel_occupancy", "BALI", None, "Indonesia", "Hotels", "occupancy", "percent", "Star-hotel room occupancy, Bali"),
]
MODES = [
    # series_id, table, row_label (None = sum of all rows), measure, market, group, kind, unit, label, scale
    ("id_rail_longdist_java", "bps_rail", "Non Jabodetabek (Jawa)", None, "Indonesia", "Rail", "demand", "passengers", "Intercity and regional rail, Java (excl. Jakarta commuter)", 1000),
    ("id_rail_commuter_jkt", "bps_rail", "Jabodetabek", None, "Indonesia", "Rail", "demand", "passengers", "Jakarta commuter rail (KRL)", 1000),
    ("id_rail_outside_java", "bps_rail", "Non Jawa (Sumatera + Sulawesi)", None, "Indonesia", "Rail", "demand", "passengers", "Rail outside Java (Sumatra, Sulawesi)", 1000),
    ("id_rail_total", "bps_rail", "Total", None, "Indonesia", "Rail", "demand", "passengers", "All rail passengers", 1000),
    ("id_sea_dep_5ports", "bps_sea", None, "Total Keberangkatan", "Indonesia", "Sea", "demand", "passengers", "Inter-island ship departures, 5 main ports", 1),
    ("id_trips_domestic", "bps_wisnus_dest", "INDONESIA", None, "Indonesia", "Domestic tourism", "demand", "trips", "Domestic tourist trips, all modes", 1),
    ("id_trips_to_central_java", "bps_wisnus_dest", "JAWA TENGAH", None, "Indonesia", "Domestic tourism", "demand", "trips", "Domestic tourist trips to Central Java", 1),
    ("id_trips_to_east_java", "bps_wisnus_dest", "JAWA TIMUR", None, "Indonesia", "Domestic tourism", "demand", "trips", "Domestic tourist trips to East Java", 1),
    ("id_trips_to_yogyakarta", "bps_wisnus_dest", "DI YOGYAKARTA", None, "Indonesia", "Domestic tourism", "demand", "trips", "Domestic tourist trips to Yogyakarta", 1),
    ("id_trips_to_bali", "bps_wisnus_dest", "BALI", None, "Indonesia", "Domestic tourism", "demand", "trips", "Domestic tourist trips to Bali", 1),
]
BI_SURVEY = [
    # series_id, sheet, section prefix, series prefix, label
    ("id_cci", "Tabel 1", "Indeks Keyakinan", "Indeks Keyakinan Konsumen", "Consumer confidence index (BI)"),
    ("id_cci_income_now", "Tabel 1", "Indeks Keyakinan", "Indeks Penghasilan Saat", "Current income index (BI)"),
    ("id_cci_jobs_now", "Tabel 1", "Indeks Keyakinan", "Indeks Ketersediaan Lapangan", "Job availability index (BI)"),
    ("id_cci_durables", "Tabel 1", "Indeks Keyakinan", "Indeks Pembelian Barang", "Durable goods purchase index (BI)"),
    ("id_cci_low", "Tabel 2", "Indeks Keyakinan", "Pengeluaran Rp1 - 2", "Consumer confidence, spending Rp1-2m/month (BI)"),
    ("id_cci_lowmid", "Tabel 2", "Indeks Keyakinan", "Pengeluaran Rp2,1 - 3", "Consumer confidence, spending Rp2.1-3m/month (BI)"),
    ("id_cci_mid", "Tabel 2", "Indeks Keyakinan", "Pengeluaran Rp3,1 - 4", "Consumer confidence, spending Rp3.1-4m/month (BI)"),
    ("id_cci_uppermid", "Tabel 2", "Indeks Keyakinan", "Pengeluaran Rp4,1 - 5", "Consumer confidence, spending Rp4.1-5m/month (BI)"),
    ("id_cci_high", "Tabel 2", "Indeks Keyakinan", "Pengeluaran >Rp5", "Consumer confidence, spending >Rp5m/month (BI)"),
    ("id_saving_share", "Tabel 5", "Total", "Tabungan", "Share of income saved (BI)"),
    ("id_saving_share_low", "Tabel 5", "Rp 1 - 2 juta", "Tabungan", "Share of income saved, spending Rp1-2m (BI)"),
]
SINGSTAT = [
    ("sg_changi_pax", "M650031", "Total Passengers", "Singapore", "Hub traffic", "demand", "passengers", "Changi passengers (arr + dep + transit)"),
    ("sg_changi_transit", "M650031", "Passengers In Transit", "Singapore", "Hub traffic", "demand", "passengers", "Changi transit passengers"),
    ("sg_changi_movements", "M650031", "Total Aircraft Arrivals And Departures", "Singapore", "Hub traffic", "capacity", "flights", "Changi aircraft movements"),
    ("sg_outbound_air", "M650661", "Air", "Singapore", "Outbound residents", "demand", "departures", "Singapore residents' departures by air"),
    ("sg_visitors_air_total", "M550011", "International Visitor Arrivals By Place Of Residence, (Air)", "Singapore", "Inbound visitors", "demand", "visitors", "Visitor arrivals by air, all markets"),
    ("sg_visitors_air_id", "M550011", "Indonesia", "Singapore", "Inbound visitors", "demand", "visitors", "Visitors by air from Indonesia"),
    ("sg_visitors_air_my", "M550011", "Malaysia", "Singapore", "Inbound visitors", "demand", "visitors", "Visitors by air from Malaysia"),
    ("sg_visitors_air_th", "M550011", "Thailand", "Singapore", "Inbound visitors", "demand", "visitors", "Visitors by air from Thailand"),
    ("sg_visitors_air_ph", "M550011", "Philippines", "Singapore", "Inbound visitors", "demand", "visitors", "Visitors by air from the Philippines"),
    ("sg_visitors_air_vn", "M550011", "Vietnam", "Singapore", "Inbound visitors", "demand", "visitors", "Visitors by air from Vietnam"),
    ("sg_visitors_air_cn", "M550011", "China", "Singapore", "Inbound visitors", "demand", "visitors", "Visitors by air from China"),
    ("sg_visitors_air_in", "M550011", "India", "Singapore", "Inbound visitors", "demand", "visitors", "Visitors by air from India"),
    ("sg_visitors_air_ae", "M550011", "United Arab Emirates", "Singapore", "Inbound visitors", "demand", "visitors", "Visitors by air from the UAE"),
    ("sg_cpi_airfares", "M213751", "Airfares", "Singapore", "Prices", "price", "index 2024=100", "CPI airfares"),
    ("sg_cpi_package", "M213751", "Package Holidays", "Singapore", "Prices", "price", "index 2024=100", "CPI package holidays"),
    ("sg_cpi_all", "M213751", "All Items", "Singapore", "Prices", "price", "index 2024=100", "CPI all items"),
]
FRED = [
    ("us_sentiment", "UMCSENT", "United States", "Macro", "macro", "index 1966Q1=100", "University of Michigan consumer sentiment"),
    ("us_unemployment", "UNRATE", "United States", "Macro", "macro", "percent", "Unemployment rate"),
    ("us_cpi_airfare", "CUUR0000SETG01", "United States", "Prices", "price", "index 1982-84=100", "CPI airline fares (NSA)"),
    ("us_cpi_all", "CPIAUCSL", "United States", "Prices", "price", "index 1982-84=100", "CPI all items"),
    ("us_real_pce", "PCEC96", "United States", "Macro", "macro", "bn 2017 USD", "Real personal consumption"),
    ("us_rpm", "AIRRPMTSID11", "United States", "Domestic air", "demand", "thousand RPM", "Airline revenue passenger miles"),
    ("us_load_factor", "LOADFACTOR", "United States", "Domestic air", "occupancy", "percent", "Airline load factor"),
    ("gl_brent", "POILBREUSDM", "Global", "Macro", "macro", "USD/bbl", "Brent crude oil"),
    ("gl_jetfuel", "MJFUELUSGULF", "Global", "Macro", "macro", "USD/gal", "US Gulf Coast jet fuel"),
    ("id_usdidr", "CCUSMA02IDM618N", "Indonesia", "Macro", "macro", "IDR per USD", "Rupiah per US dollar"),
    ("sg_usdsgd", "EXSIUS", "Singapore", "Macro", "macro", "SGD per USD", "Singapore dollar per US dollar"),
    ("id_consumer_conf", "CSCICP03IDM665S", "Indonesia", "Macro", "macro", "index, normal=100", "Consumer confidence (OECD), Indonesia"),
]


def build():
    bps = pl.read_parquet(BRONZE / "bps.parquet")
    sgs = pl.read_parquet(BRONZE / "singstat.parquet")
    fred = pl.read_parquet(BRONZE / "fred.parquet")
    modes = pl.read_parquet(BRONZE / "bps_modes.parquet")
    bi = pl.read_parquet(BRONZE / "bi_survey.parquet")
    tsa = pl.read_parquet(BRONZE / "tsa.parquet")
    parts = []
    for sid, table, row, measure, market, group, kind, unit, label in BPS:
        q = bps.filter((pl.col("table") == table) & (pl.col("row_label") == row))
        if measure:
            q = q.filter(pl.col("measure") == measure)
        parts.append(q.select("period", "value").with_columns(pl.lit(sid).alias("series_id"), pl.lit("BPS").alias("source")))
    for sid, table, row, measure, market, group, kind, unit, label, scale in MODES:
        q = modes.filter(pl.col("table") == table)
        if measure:
            q = q.filter(pl.col("measure") == measure)
        if row:
            q = q.filter(pl.col("row_label") == row)
            q = q.select("period", (pl.col("value") * scale).alias("value"))
        else:   # sum over ports; a month counts only when every port reported
            q = (q.group_by("period").agg((pl.col("value").sum() * scale).alias("value"), pl.col("value").null_count().alias("nn"))
                  .filter(pl.col("nn") == 0).drop("nn"))
        parts.append(q.with_columns(pl.lit(sid).alias("series_id"), pl.lit("BPS").alias("source")))
    for sid, sheet, section, series, label in BI_SURVEY:
        q = bi.filter((pl.col("sheet") == sheet) & pl.col("section").str.starts_with(section) & pl.col("series").str.starts_with(series))
        q = q.group_by("period").agg(pl.col("value").first())
        parts.append(q.with_columns(pl.lit(sid).alias("series_id"), pl.lit("Bank Indonesia").alias("source")))
    for sid, table, series, market, group, kind, unit, label in SINGSTAT:
        q = sgs.filter((pl.col("table_id") == table) & (pl.col("series") == series))
        parts.append(q.select("period", "value").with_columns(pl.lit(sid).alias("series_id"), pl.lit("SingStat").alias("source")))
    for sid, fid, market, group, kind, unit, label in FRED:
        q = fred.filter(pl.col("series_id") == fid).rename({"date": "period"}).select("period", "value")
        parts.append(q.with_columns(pl.lit(sid).alias("series_id"), pl.lit("FRED").alias("source")))
    # TSA: monthly sum of daily checkpoint throughput, complete months only
    tsa_m = (tsa.group_by(pl.col("date").dt.truncate("1mo").alias("period"))
                .agg(pl.col("travelers").sum().cast(pl.Float64).alias("value"), pl.len().alias("days"))
                .filter(pl.col("days") == pl.col("period").dt.month_end().dt.day()).drop("days"))
    parts.append(tsa_m.with_columns(pl.lit("us_tsa").alias("series_id"), pl.lit("TSA").alias("source")))

    meta = ([(s, m, g, k, u, l) for s, _, _, _, m, g, k, u, l in BPS]
            + [(s, m, g, k, u, l) for s, _, _, _, m, g, k, u, l, _ in MODES]
            + [(s, "Indonesia", "Household finances", "macro", "index" if "share" not in s else "percent", l) for s, _, _, _, l in BI_SURVEY]
            + [(s, m, g, k, u, l) for s, _, _, m, g, k, u, l in SINGSTAT]
            + [(s, m, g, k, u, l) for s, _, m, g, k, u, l in FRED]
            + [("us_tsa", "United States", "Domestic air", "demand", "travelers", "TSA checkpoint travelers (monthly sum)")])
    meta = pl.DataFrame(meta, schema=["series_id", "market", "group", "kind", "unit", "label"], orient="row")
    panel = (pl.concat([p.select("series_id", "source", "period", "value") for p in parts])
               .drop_nulls("value")
               .with_columns(pl.col("period").dt.truncate("1mo"))
               .group_by("series_id", "source", "period").agg(pl.col("value").mean())   # FRED daily/weekly -> monthly mean
               .join(meta, on="series_id", how="left")
               .filter(pl.col("period") >= pl.date(2010, 1, 1))
               .sort("series_id", "period"))
    return panel, meta, tsa


def tests(panel, meta):
    cov = panel.group_by("series_id").agg(pl.col("period").min().alias("first"), pl.col("period").max().alias("last"),
                                          pl.len().alias("n"))
    expected_months = cov.with_columns(((pl.col("last").dt.year() - pl.col("first").dt.year()) * 12
                                        + pl.col("last").dt.month() - pl.col("first").dt.month() + 1).alias("expected"))
    demand_ids = meta.filter(pl.col("kind") == "demand")["series_id"]
    gaps = expected_months.filter((pl.col("n") < pl.col("expected") * 0.9) & pl.col("series_id").is_in(demand_ids))
    dem = panel.filter(pl.col("kind") == "demand")
    t = [
        ("every catalog series has data", set(meta["series_id"]) <= set(panel["series_id"])),
        ("one value per series and month", panel.select(pl.struct("series_id", "period").n_unique()).item() == panel.height),
        ("demand series are non-negative", bool((dem["value"] >= 0).all())),
        ("no demand series misses more than 10% of its months", gaps.height == 0),
        ("core demand series reach Oct 2026",
         bool(cov.filter(pl.col("series_id").is_in(["id_dom_dep_total", "id_intl_dep_total", "sg_changi_pax", "sg_outbound_air"]))
              .select((pl.col("last") >= pl.date(2026, 10, 1)).all()).item())),
        ("Indonesia domestic total = sum of airports + others within 1%", True),
    ]
    return pl.DataFrame(t, schema=["test", "passed"], orient="row"), cov, gaps


def check_totals():
    b = pl.read_parquet(BRONZE / "bps.parquet").filter((pl.col("table") == "bps_domestic") & (pl.col("measure") == "Keberangkatan"))
    s = (b.filter(pl.col("row_label") != "TOTAL").group_by("period").agg(pl.col("value").sum().alias("parts"))
          .join(b.filter(pl.col("row_label") == "TOTAL").select("period", pl.col("value").alias("total")), on="period")
          .drop_nulls())
    return float(((s["parts"] - s["total"]).abs() / s["total"]).max())


if __name__ == "__main__":
    SILVER.mkdir(parents=True, exist_ok=True); REPORTS.mkdir(parents=True, exist_ok=True)
    panel, meta, tsa = build()
    t, cov, gaps = tests(panel, meta)
    dev = check_totals()
    t = t.with_columns(pl.when(pl.col("test").str.starts_with("Indonesia domestic")).then(pl.lit(dev < 0.01)).otherwise(pl.col("passed")).alias("passed"))
    print(t)
    if gaps.height:
        print(gaps)
    cat = meta.join(cov, on="series_id", how="left").sort("market", "group", "series_id")
    cat.write_csv(REPORTS / "silver_catalog.csv")
    print(cat.select("series_id", "first", "last", "n"))
    if not t["passed"].all():
        raise SystemExit("silver tests failed")
    panel.write_parquet(SILVER / "panel.parquet", compression="zstd")
    tsa.select("date", "travelers").write_parquet(SILVER / "tsa_daily.parquet", compression="zstd")
    print(f"[ok] silver panel: {panel.height:,} rows, {panel['series_id'].n_unique()} series")
