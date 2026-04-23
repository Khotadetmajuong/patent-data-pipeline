# Patent Data Pipeline

## Overview
A complete data pipeline that processes 9.4 million US patents (1976-2025) from USPTO PatentsView data.

## Data Source
- USPTO PatentsView: https://data.uspto.gov/bulkdata/datasets/pvgpatdis

## Pipeline Steps
1. **Data Collection** - Download patent, inventor, assignee, and location data
2. **Data Cleaning** - pandas for deduplication and missing value handling
3. **Database Storage** - SQLite with 5 normalized tables
4. **SQL Analysis** - 7 analytical queries (Top inventors, companies, countries, trends, CTE, ranking)
5. **Reports** - Console, CSV, and JSON outputs

## Files in this Repository

### Scripts
- `scripts/clean_all_data.py` - Loads and cleans all data files
- `scripts/run_queries.py` - Executes all 7 SQL queries
- `scripts/generate_reports.py` - Creates final reports

### SQL
- `sql/schema.sql` - Database schema
- `sql/queries.sql` - All 7 queries (Q1-Q7)

### Reports (generated after running)
- `reports/top_inventors.csv`
- `reports/top_companies.csv`
- `reports/top_countries.csv`
- `reports/patents_per_year.csv`
- `reports/inventor_ranking.csv`
- `reports/country_trends.csv`
- `reports/report.json`

## How to Reproduce

### Prerequisites
```bash
pip install -r requirements.txt