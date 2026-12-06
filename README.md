# 🏙️ Urban Pulse: NYC 311 Citizen Complaint Intelligence & Resolution Analytics

## 1. Project Overview
Urban Pulse is an end-to-end civic data analytics pipeline built on **NYC 311 Service Requests** data from NYC Open Data (`erm2-nwe9`). The workflow ingests ~100,000 service requests via the Socrata API, validates and enriches records in Python, loads the cleaned dataset into MySQL (`urban_pulse_db.service_requests`) via staging validation, executes 15 core analyst investigations, and presents interactive insights through a 5-KPI Streamlit dashboard.

---

## 2. Project Architecture & Repository Structure
```text
Urban_Pulse/
├── 01_data_scraping.ipynb       # Paginated NYC Open Data API extraction with retry logic
├── 02_cleaning_and_eda.ipynb    # Type parsing, deduplication, quality flags, stats & plots
├── 03_mysql_analysis.ipynb      # MySQL staging load, row validation & 15 analyst tasks
├── app.py                       # Interactive Streamlit dashboard (5 KPIs + filters + maps)
├── nyc311_raw_snapshot.csv      # Raw API extract (unmodified snapshot)
├── nyc311_cleaned.csv           # Analysis-ready dataset with derived & quality-flag columns
└── README.md                    # Data dictionary, validation log, findings & limitations
