# Dashboard

Streamlit dashboard for Nataru Under Pressure, designed as a holiday travel journal: a boarding-pass header with the short answer, one ticket per transport mode (Nataru 2025 change and the locked Dec 2026 forecast), then five stops:

- **How people travelled**: change by mode for any season since 2018, holiday month vs ordinary months, flying's share of intercity trips
- **Household budgets**: Bank Indonesia confidence by spending group, savings, jobs and income
- **Nataru 2026 forecast**: the frozen forecast under three job-market scenarios, a forecast table, and the backtest against "same month last year"
- **Explore the data**: any series, year-on-year or monthly level
- **How it works**: question, data, model, backtest rule and limitations

Run locally: `streamlit run dashboard/app.py`. Deploy on Streamlit Community Cloud with main file `dashboard/app.py`. The theme colours live in `.streamlit/config.toml`. Icons are Material Icons (Apache License 2.0).
