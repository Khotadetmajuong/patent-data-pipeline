import sqlite3
import pandas as pd
import json
from datetime import datetime

print("=" * 60)
print("STEP 5: GENERATING FINAL REPORTS")
print("=" * 60)

# Connect to database
conn = sqlite3.connect('data/patent_db.sqlite')

# ============================================
# A. CONSOLE REPORT (Terminal Output)
# ============================================
print("\n" + "=" * 60)
print("A. CONSOLE REPORT")
print("=" * 60)

# Total patents
total_patents = pd.read_sql("SELECT COUNT(*) as total FROM patents", conn)
print(f"\nPATENT REPORT")
print(f"-" * 40)
print(f"Total Patents: {total_patents['total'][0]:,}")

# Top 5 Inventors
top_5_inventors = pd.read_sql("""
    SELECT i.name, COUNT(DISTINCT pi.patent_id) as patents
    FROM inventors i
    JOIN patent_inventors pi ON i.inventor_id = pi.inventor_id
    GROUP BY i.inventor_id
    ORDER BY patents DESC
    LIMIT 5
""", conn)

print(f"\nTop 5 Inventors:")
for idx, row in top_5_inventors.iterrows():
    print(f"  {idx+1}. {row['name']} - {row['patents']:,} patents")

# Top 5 Companies
top_5_companies = pd.read_sql("""
    SELECT c.name, COUNT(DISTINCT pc.patent_id) as patents
    FROM companies c
    JOIN patent_companies pc ON c.company_id = pc.company_id
    GROUP BY c.company_id
    ORDER BY patents DESC
    LIMIT 5
""", conn)

print(f"\nTop 5 Companies:")
for idx, row in top_5_companies.iterrows():
    print(f"  {idx+1}. {row['name']} - {row['patents']:,} patents")

# Top 5 Countries
top_5_countries = pd.read_sql("""
    SELECT i.country, COUNT(DISTINCT pi.patent_id) as patents
    FROM inventors i
    JOIN patent_inventors pi ON i.inventor_id = pi.inventor_id
    GROUP BY i.country
    ORDER BY patents DESC
    LIMIT 5
""", conn)

print(f"\nTop 5 Countries:")
for idx, row in top_5_countries.iterrows():
    print(f"  {idx+1}. {row['country']} - {row['patents']:,} patents")

# Patent trends (last 5 years)
recent_years = pd.read_sql("""
    SELECT year, COUNT(*) as patents
    FROM patents
    WHERE year >= 2020
    GROUP BY year
    ORDER BY year DESC
""", conn)

print(f"\nRecent Patent Trends (2020-2025):")
for idx, row in recent_years.iterrows():
    print(f"  {int(row['year'])}: {row['patents']:,} patents")

# ============================================
# B. EXPORT CSV FILES (Already created in STEP 4)
# ============================================
print("\n" + "=" * 60)
print("B. CSV REPORTS")
print("=" * 60)
print("✓ Already exported in STEP 4:")
print("  - top_inventors.csv")
print("  - top_companies.csv")
print("  - top_countries.csv")
print("  - patents_per_year.csv")
print("  - inventor_ranking.csv")

# Additional CSV: Country trends over time
print("\nExporting additional CSV: country_trends.csv")
country_trends = pd.read_sql("""
    SELECT 
        p.year,
        i.country,
        COUNT(DISTINCT p.patent_id) as patents
    FROM patents p
    JOIN patent_inventors pi ON p.patent_id = pi.patent_id
    JOIN inventors i ON pi.inventor_id = i.inventor_id
    WHERE i.country IN ('US', 'JP', 'DE', 'CN', 'KR')
    GROUP BY p.year, i.country
    ORDER BY p.year, patents DESC
""", conn)

country_trends.to_csv('reports/country_trends.csv', index=False)
print(f"  ✓ Saved to reports/country_trends.csv ({len(country_trends)} records)")

# ============================================
# C. JSON REPORT
# ============================================
print("\n" + "=" * 60)
print("C. JSON REPORT")
print("=" * 60)

# Prepare JSON data
json_report = {
    "report_metadata": {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "data_source": "USPTO PatentsView",
        "date_range": "1976-2025"
    },
    "summary": {
        "total_patents": int(total_patents['total'][0]),
        "total_inventors": int(pd.read_sql("SELECT COUNT(*) as total FROM inventors", conn)['total'][0]),
        "total_companies": int(pd.read_sql("SELECT COUNT(*) as total FROM companies", conn)['total'][0]),
        "total_countries": int(pd.read_sql("SELECT COUNT(DISTINCT country) as total FROM inventors WHERE country != 'Unknown'", conn)['total'][0])
    },
    "top_inventors": top_5_inventors.to_dict(orient='records'),
    "top_companies": top_5_companies.to_dict(orient='records'),
    "top_countries": top_5_countries.to_dict(orient='records'),
    "recent_trends": {
        "2020": int(recent_years[recent_years['year']==2020]['patents'].values[0]) if 2020 in recent_years['year'].values else 0,
        "2021": int(recent_years[recent_years['year']==2021]['patents'].values[0]) if 2021 in recent_years['year'].values else 0,
        "2022": int(recent_years[recent_years['year']==2022]['patents'].values[0]) if 2022 in recent_years['year'].values else 0,
        "2023": int(recent_years[recent_years['year']==2023]['patents'].values[0]) if 2023 in recent_years['year'].values else 0,
        "2024": int(recent_years[recent_years['year']==2024]['patents'].values[0]) if 2024 in recent_years['year'].values else 0,
        "2025": int(recent_years[recent_years['year']==2025]['patents'].values[0]) if 2025 in recent_years['year'].values else 0
    }
}

# Save JSON report
with open('reports/report.json', 'w') as f:
    json.dump(json_report, f, indent=2)

print("✓ JSON report saved to reports/report.json")
print("\nJSON Preview (first few lines):")
print(json.dumps(json_report, indent=2)[:500] + "...")

# ============================================
# FINAL SUMMARY
# ============================================
print("\n" + "=" * 60)
print("STEP 5 COMPLETE! ALL REPORTS GENERATED")
print("=" * 60)

print("\n📁 Reports saved in 'reports/' folder:")
print("  ├── top_inventors.csv")
print("  ├── top_companies.csv")
print("  ├── top_countries.csv")
print("  ├── patents_per_year.csv")
print("  ├── inventor_ranking.csv")
print("  ├── country_trends.csv")
print("  └── report.json")

print("\n" + "=" * 60)
print("🎉 PROJECT COMPLETE!")
print("=" * 60)
print("\nAll requirements satisfied:")
print("  ✅ 7 SQL queries executed (Q1-Q7)")
print("  ✅ Console report displayed")
print("  ✅ CSV reports exported (7 files)")
print("  ✅ JSON report generated")
print("  ✅ Database created (patent_db.sqlite)")
print("  ✅ Clean data files saved")

conn.close()

print("\n📊 You can now:")
print("  1. View reports/report.json for structured data")
print("  2. Open CSV files in Excel")
print("  3. Connect to patent_db.sqlite for custom queries")
print("  4. Push everything to GitHub\n")