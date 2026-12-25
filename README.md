# Operation Drishti — India Defence Budget & Arms Transfers Analytics

An end-to-end data analytics portfolio project analyzing India's **Union Budget 2026–27 (Defence Services Revenue)** alongside **SIPRI Arms Transfers (2015–2025)** to evaluate spending priorities, major defence suppliers, and weapon category trends.

![Operation Drishti Dashboard](docs/dashboard_preview.png?v=3)

## Tech Stack
- **Database:** PostgreSQL 16 (with analytical SQL Views)
- **ETL & Cleaning:** Python (Pandas, SQLAlchemy, psycopg2, python-dotenv)
- **Visualization:** Power BI Desktop
- **Data Sources:**
  - [Union Budget 2026–27 — Demand No. 20 (Defence Services Revenue)](https://indiasets.org/datasets/ds_budget_2026_27_demand_020_defence_services_revenue/)
  - [SIPRI Arms Transfers Database (India, 2015–2025)](https://armstransfers.sipri.org/ArmsTransfer/TransferRegister)

## Project Architecture
```text
operation-drishti/
├── data/
│   ├── raw/                  # Raw CSV downloads (Union Budget & SIPRI)
│   └── processed/            # Cleaned CSV outputs from Python ETL
├── docs/
│   └── dashboard_preview.png # Power BI Executive Overview screenshot
├── powerbi/
│   └── operation_drishti.pbix# Power BI Desktop dashboard file
├── sql/
│   └── analysis.sql          # Analytical queries & Power BI views
├── src/
│   ├── inspect_data.py       # Raw CSV profiling & schema inspection
│   └── etl_pipeline.py       # Automated cleaning & PostgreSQL loader
├── .gitignore
├── requirements.txt
└── README.md
