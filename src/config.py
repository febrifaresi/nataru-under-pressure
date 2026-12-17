"""Paths and project-wide settings for Holiday Demand Under Pressure."""
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
BRONZE = DATA / "bronze"
SILVER = DATA / "silver"
GOLD = DATA / "gold"
REPORTS = ROOT / "reports"
FIG = REPORTS / "figures"
MODELS = ROOT / "models"

# Forecast origin: the last month every core series has data for. Forecasts made from here
# are frozen (committed with a date) and checked when the actuals are published.
FORECAST_ORIGIN = "2026-10"
FORECAST_MADE_ON = "2026-12-17"

# Moving holidays (first day of the holiday). Sources: Indonesian government SKB calendars
# (Idul Fitri, Idul Adha), lunar calendar (Chinese New Year), US federal calendar.
IDUL_FITRI = {2017: date(2017, 6, 25), 2018: date(2018, 6, 15), 2019: date(2019, 6, 5), 2020: date(2020, 5, 24),
              2021: date(2021, 5, 13), 2022: date(2022, 5, 2), 2023: date(2023, 4, 22), 2024: date(2024, 4, 10),
              2025: date(2025, 3, 31), 2026: date(2026, 3, 20), 2027: date(2027, 3, 10)}
IDUL_ADHA = {2017: date(2017, 9, 1), 2018: date(2018, 8, 22), 2019: date(2019, 8, 11), 2020: date(2020, 7, 31),
             2021: date(2021, 7, 20), 2022: date(2022, 7, 10), 2023: date(2023, 6, 29), 2024: date(2024, 6, 17),
             2025: date(2025, 6, 6), 2026: date(2026, 5, 27), 2027: date(2027, 5, 16)}
CHINESE_NEW_YEAR = {2016: date(2016, 2, 8), 2017: date(2017, 1, 28), 2018: date(2018, 2, 16), 2019: date(2019, 2, 5),
                    2020: date(2020, 1, 25), 2021: date(2021, 2, 12), 2022: date(2022, 2, 1), 2023: date(2023, 1, 22),
                    2024: date(2024, 2, 10), 2025: date(2025, 1, 29), 2026: date(2026, 2, 17), 2027: date(2027, 2, 6)}

# COVID period, excluded from model fitting (travel restrictions, not demand)
COVID_START, COVID_END = "2020-03", "2022-12"

MONTHS_ID = {"Januari": 1, "Februari": 2, "Maret": 3, "April": 4, "Mei": 5, "Juni": 6, "Juli": 7,
             "Agustus": 8, "September": 9, "Oktober": 10, "November": 11, "Desember": 12}
