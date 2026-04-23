import sqlite3
import pandas as pd

print("=" * 60)
print("STEP 4: RUNNING SQL QUERIES (Q1 - Q7)")
print("=" * 60)

# Connect to database
conn = sqlite3.connect('data/patent_db.sqlite')

# ============================================
# Q1: Top Inventors (Who has the most patents?)
# ============================================
print("\n" + "=" * 60)
print("Q1: TOP INVENTORS")
print("=" * 60)

q1 = """
SELECT 
    i.name,
    COUNT(DISTINCT pi.patent_id) as patent_count
FROM inventors i
JOIN patent_inventors pi ON i.inventor_id = pi.inventor_id
GROUP BY i.inventor_id
ORDER BY patent_count DESC
LIMIT 10
"""

df_q1 = pd.read_sql(q1, conn)
print(df_q1.to_string(index=False))

# ============================================
# Q2: Top Companies (Which companies own the most patents?)
# ============================================
print("\n" + "=" * 60)
print("Q2: TOP COMPANIES")
print("=" * 60)

q2 = """
SELECT 
    c.name,
    COUNT(DISTINCT pc.patent_id) as patent_count
FROM companies c
JOIN patent_companies pc ON c.company_id = pc.company_id
GROUP BY c.company_id
ORDER BY patent_count DESC
LIMIT 10
"""

df_q2 = pd.read_sql(q2, conn)
print(df_q2.to_string(index=False))

# ============================================
# Q3: Top Countries (Which countries produce the most patents?)
# ============================================
print("\n" + "=" * 60)
print("Q3: TOP COUNTRIES")
print("=" * 60)

q3 = """
SELECT 
    i.country,
    COUNT(DISTINCT pi.patent_id) as patent_count
FROM inventors i
JOIN patent_inventors pi ON i.inventor_id = pi.inventor_id
GROUP BY i.country
ORDER BY patent_count DESC
LIMIT 10
"""

df_q3 = pd.read_sql(q3, conn)
print(df_q3.to_string(index=False))

# ============================================
# Q4: Trends Over Time (How many patents are created each year?)
# ============================================
print("\n" + "=" * 60)
print("Q4: PATENTS PER YEAR (TRENDS OVER TIME)")
print("=" * 60)

q4 = """
SELECT 
    year,
    COUNT(*) as num_patents
FROM patents
WHERE year IS NOT NULL
GROUP BY year
ORDER BY year
"""

df_q4 = pd.read_sql(q4, conn)
print(df_q4.to_string(index=False))
print(f"\nTotal years: {len(df_q4)}")

# ============================================
# Q5: JOIN Query (Combine patents with inventors and companies)
# ============================================
print("\n" + "=" * 60)
print("Q5: JOIN QUERY (Patents + Inventors + Companies)")
print("=" * 60)

q5 = """
SELECT 
    p.patent_id,
    p.title,
    i.name as inventor_name,
    c.name as company_name,
    p.year
FROM patents p
JOIN patent_inventors pi ON p.patent_id = pi.patent_id
JOIN inventors i ON pi.inventor_id = i.inventor_id
JOIN patent_companies pc ON p.patent_id = pc.patent_id
JOIN companies c ON pc.company_id = c.company_id
LIMIT 20
"""

df_q5 = pd.read_sql(q5, conn)
print(df_q5.to_string(index=False))

# ============================================
# Q6: CTE Query (WITH statement - Break complex query into steps)
# ============================================
print("\n" + "=" * 60)
print("Q6: CTE QUERY (Inventors with more than 100 patents)")
print("=" * 60)

q6 = """
WITH inventor_patent_counts AS (
    SELECT 
        i.inventor_id,
        i.name,
        COUNT(DISTINCT pi.patent_id) as num_patents
    FROM inventors i
    JOIN patent_inventors pi ON i.inventor_id = pi.inventor_id
    GROUP BY i.inventor_id
)
SELECT 
    name,
    num_patents
FROM inventor_patent_counts
WHERE num_patents > 100
ORDER BY num_patents DESC
LIMIT 20
"""

df_q6 = pd.read_sql(q6, conn)
print(df_q6.to_string(index=False))

# ============================================
# Q7: Ranking Query (Rank inventors using window functions)
# ============================================
print("\n" + "=" * 60)
print("Q7: RANKING QUERY (Top 20 Inventors with Ranks)")
print("=" * 60)

q7 = """
SELECT 
    i.name,
    COUNT(DISTINCT pi.patent_id) as patent_count,
    RANK() OVER (ORDER BY COUNT(DISTINCT pi.patent_id) DESC) as rank,
    DENSE_RANK() OVER (ORDER BY COUNT(DISTINCT pi.patent_id) DESC) as dense_rank
FROM inventors i
JOIN patent_inventors pi ON i.inventor_id = pi.inventor_id
GROUP BY i.inventor_id
ORDER BY patent_count DESC
LIMIT 20
"""

df_q7 = pd.read_sql(q7, conn)
print(df_q7.to_string(index=False))

# ============================================
# Save all query results to CSV files
# ============================================
print("\n" + "=" * 60)
print("SAVING QUERY RESULTS TO CSV FILES")
print("=" * 60)

df_q1.to_csv('reports/top_inventors.csv', index=False)
df_q2.to_csv('reports/top_companies.csv', index=False)
df_q3.to_csv('reports/top_countries.csv', index=False)
df_q4.to_csv('reports/patents_per_year.csv', index=False)
df_q7.to_csv('reports/inventor_ranking.csv', index=False)

print("✓ Saved to /reports folder:")
print("  - top_inventors.csv")
print("  - top_companies.csv")
print("  - top_countries.csv")
print("  - patents_per_year.csv")
print("  - inventor_ranking.csv")

conn.close()

print("\n" + "=" * 60)
print("✓ STEP 4 COMPLETE!")
print("=" * 60)
print("\nAll 7 queries executed successfully!")
print("Next: STEP 5 - Generate Final Reports (Console, CSV, JSON)")