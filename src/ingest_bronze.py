"""Bronze: raw downloads -> tidy long Parquet, one file per source, plus lineage.

    data/raw/bps_tables_raw.txt        -> bronze/bps.parquet       (table, year, row_label, measure, month, value)
    data/raw/singstat_tables_raw.csv   -> bronze/singstat.parquet  (table_id, series, period, value)
    data/raw/fred_macro_raw.csv        -> bronze/fred.parquet      (series_id, date, value)
    data/raw/tsa_checkpoint_daily.csv  -> bronze/tsa.parquet       (date, travelers)
    data/raw/bps_modes_raw.txt         -> bronze/bps_modes.parquet (rail, sea, domestic tourist trips)
    data/raw/bi_sk/*.xlsx              -> bronze/bi_survey.parquet (Bank Indonesia Consumer Survey)

BPS tables were scraped from the rendered table pages on bps.go.id, one block per table and
year: a header line (`YEAR|H|` + header rows, cells as `text*colspan`, rows joined by ` // `)
and one line per table row (`YEAR|R|label;v1;v2;...`). Numbers use Indonesian formatting
(`.` thousands, `,` decimals); `-` means not yet published.

Run:  python src/ingest_bronze.py
"""
from datetime import date, datetime, timezone

import polars as pl

from config import BRONZE, MONTHS_ID, RAW

NOW = datetime.now(timezone.utc).isoformat(timespec="seconds")


def id_number(s: str):
    s = s.strip()
    if s in ("", "-", "...", "…", "x"):
        return None
    return float(s.replace(".", "").replace(",", "."))


def expand(cells):
    """`text*colspan` cells -> list of texts repeated by colspan."""
    out = []
    for c in cells:
        text, _, span = c.rpartition("*")
        out += [text] * int(span or 1)
    return out


def parse_bps(path):
    recs, table = [], None
    header = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("### "):
            table = line[4:].strip()
            continue
        if not line or line.startswith("#") or table is None:
            continue
        if line.endswith("|NOOPTION"):
            continue
        year, kind, rest = line.split("|", 2)
        if kind == "H":
            rows = [expand(r.split(";")) for r in rest.split(" // ")]
            months = rows[-1]                         # last header row: month names (+ Tahunan)
            # the measure row is the one just above the year row, when there is one
            measure = rows[-3] if len(rows) >= 4 and len(rows[-3]) == len(months) else [""] * len(months)
            header[(table, year)] = (measure, months)
            continue
        cells = rest.split(";")
        label, values = cells[0], cells[1:]
        measure, months = header[(table, year)]
        for m, mo, v in zip(measure, months, values):
            if mo not in MONTHS_ID:                   # skip annual totals
                continue
            recs.append((table.replace("_a", "").replace("_b", "") if table.startswith("bps_wisman_passport") else table,
                         int(year), label.strip(), m.strip(), MONTHS_ID[mo], id_number(v)))
    df = pl.DataFrame(recs, schema=["table", "year", "row_label", "measure", "month", "value"], orient="row")
    return df.with_columns(pl.date(pl.col("year"), pl.col("month"), 1).alias("period"),
                           pl.lit(path.name).alias("_source_file"), pl.lit(NOW).alias("_ingested_at"))


def parse_singstat(path):
    df = pl.read_csv(path, infer_schema_length=0)
    df = df.with_columns(
        pl.col("value").replace({"na": None, "-": None}).cast(pl.Float64, strict=False),
        pl.col("period").str.strptime(pl.Date, "%Y %b", strict=False).alias("period"),
    )
    return df.with_columns(pl.lit(path.name).alias("_source_file"), pl.lit(NOW).alias("_ingested_at"))


def parse_fred(path):
    df = pl.read_csv(path, infer_schema_length=0)
    return df.with_columns(pl.col("date").str.to_date(), pl.col("value").cast(pl.Float64, strict=False),
                           pl.lit(path.name).alias("_source_file"), pl.lit(NOW).alias("_ingested_at"))


def parse_bi_survey(path):
    """Bank Indonesia Consumer Survey data series workbook (Tabel 1, 2, 5): wide year x month
    columns under a 'KETERANGAN' header row; section headers carry a letter (A., B.) and series
    rows a leading '-'."""
    import openpyxl
    mon = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "Mei": 5, "Jun": 6, "Jul": 7, "Ags": 8, "Agu": 8,
           "Sep": 9, "Okt": 10, "Nov": 11, "Des": 12}
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    recs = []
    for sheet in ["Tabel 1", "Tabel 2", "Tabel 5"]:
        rows = list(wb[sheet].iter_rows(values_only=True))
        h = next(i for i, r in enumerate(rows) if "KETERANGAN" in [str(v).strip() if v else "" for v in r])
        years, cols, y = rows[h], {}, None
        for j, (yv, mv) in enumerate(zip(years, rows[h + 1])):
            if isinstance(yv, (int, float)):
                y = int(yv)
            if y and isinstance(mv, str) and mv.strip() in mon:
                cols[j] = (y, mon[mv.strip()])
        section = ""
        for r in rows[h + 2:]:
            cells = [str(v).strip() if v is not None else "" for v in r[:7]]
            letter = next((c for c in cells if len(c) == 2 and c.endswith(".") and c[0].isalpha()), None)
            if letter:
                section = next((c for c in cells[cells.index(letter) + 1:] if c), section)
                continue
            if "-" not in [c.strip() for c in cells]:
                continue
            label = next((c for c in cells[cells.index("-") + 1:] if c), None) if "-" in cells else None
            if not label:
                continue
            for j, (yy, mm) in cols.items():
                v = r[j] if j < len(r) else None
                if isinstance(v, (int, float)):
                    recs.append((sheet, section, label.replace("\n", " "), date(yy, mm, 1), float(v)))
    df = pl.DataFrame(recs, schema=["sheet", "section", "series", "period", "value"], orient="row")
    return df.with_columns(pl.lit(path.name).alias("_source_file"), pl.lit(NOW).alias("_ingested_at"))


def parse_tsa(path):
    df = pl.read_csv(path, infer_schema_length=0)
    return (df.with_columns(pl.col("date").str.strptime(pl.Date, "%m/%d/%Y"), pl.col("travelers").cast(pl.Int64))
              .unique("date", keep="first").sort("date")
              .with_columns(pl.lit(path.name).alias("_source_file"), pl.lit(NOW).alias("_ingested_at")))


if __name__ == "__main__":
    BRONZE.mkdir(parents=True, exist_ok=True)
    jobs = {"bps": (parse_bps, "bps_tables_raw.txt"), "singstat": (parse_singstat, "singstat_tables_raw.csv"),
            "fred": (parse_fred, "fred_macro_raw.csv"), "tsa": (parse_tsa, "tsa_checkpoint_daily.csv"),
            "bps_modes": (parse_bps, "bps_modes_raw.txt"), "bi_survey": (parse_bi_survey, "bi_sk/Data-Series-SK-November-2026.xlsx")}
    for name, (fn, fname) in jobs.items():
        p = RAW / fname
        if not p.exists():
            print(f"[skip] {fname} not found")
            continue
        df = fn(p)
        df.write_parquet(BRONZE / f"{name}.parquet", compression="zstd")
        print(f"[ok] {name}: {df.height:,} rows")
