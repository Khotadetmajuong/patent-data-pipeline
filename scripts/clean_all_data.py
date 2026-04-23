import pandas as pd
import os
import sqlite3

print("=" * 60)
print("STEP 3: CLEANING ALL PATENT DATA (WITH COUNTRIES)")
print("=" * 60)

# Paths
raw_path = "data/raw/"
clean_path = "data/clean/"
os.makedirs(clean_path, exist_ok=True)

# ============================================
# 1. LOAD LOCATION FILE (for countries)
# ============================================
print("\n1. Loading location data...")
location_df = pd.read_csv(f'{raw_path}g_location_disambiguated.tsv', sep='\t', low_memory=False)
print(f"   Loaded {len(location_df):,} location records")

# Create country lookup dictionary
location_df['country'] = location_df['disambig_country'].fillna('Unknown')
country_lookup = dict(zip(location_df['location_id'], location_df['country']))
print(f"   ✓ Country lookup created")

# ============================================
# 2. LOAD AND CLEAN PATENTS TABLE
# ============================================
print("\n2. Loading patent data...")
patents_df = pd.read_csv(f'{raw_path}g_patent.tsv', sep='\t', low_memory=False)
print(f"   Loaded {len(patents_df):,} patent records")

# Create patents table
patents = patents_df[['patent_id', 'patent_title', 'patent_date']].copy()
patents.columns = ['patent_id', 'title', 'filing_date']

# Extract year from filing_date
patents['filing_date'] = pd.to_datetime(patents['filing_date'], errors='coerce')
patents['year'] = patents['filing_date'].dt.year

# Add empty abstract (not in our data)
patents['abstract'] = ''

# Clean
patents['title'] = patents['title'].fillna('Unknown Title')
patents = patents.dropna(subset=['patent_id'])
patents = patents.drop_duplicates(subset=['patent_id'])
patents = patents[patents['year'].notna()]

print(f"   Cleaned patents: {len(patents):,} records")
print(f"   Year range: {int(patents['year'].min())} - {int(patents['year'].max())}")

# Save
patents.to_csv(f'{clean_path}clean_patents.csv', index=False)
print(f"   ✓ Saved to {clean_path}clean_patents.csv")

# ============================================
# 3. LOAD AND CLEAN INVENTORS TABLE (WITH COUNTRIES)
# ============================================
print("\n3. Loading inventor data...")
inventors_df = pd.read_csv(f'{raw_path}g_inventor_disambiguated.tsv', sep='\t', low_memory=False)
print(f"   Loaded {len(inventors_df):,} inventor records")

# Create inventors table
inventors = inventors_df[['inventor_id', 'disambig_inventor_name_first', 'disambig_inventor_name_last', 'location_id']].copy()
inventors.columns = ['inventor_id', 'first_name', 'last_name', 'location_id']

# Combine first and last name
inventors['name'] = inventors['first_name'].fillna('') + ' ' + inventors['last_name'].fillna('')
inventors['name'] = inventors['name'].str.strip()
inventors['name'] = inventors['name'].replace('', 'Unknown')

# Add country from location lookup
inventors['country'] = inventors['location_id'].map(country_lookup).fillna('Unknown')

# Keep unique inventors
inventors = inventors.drop_duplicates(subset=['inventor_id'])
inventors = inventors.dropna(subset=['inventor_id'])
inventors = inventors[['inventor_id', 'name', 'country']]

print(f"   Unique inventors: {len(inventors):,}")
print(f"   Countries represented: {inventors['country'].nunique():,}")

# Save
inventors.to_csv(f'{clean_path}clean_inventors.csv', index=False)
print(f"   ✓ Saved to {clean_path}clean_inventors.csv")

# ============================================
# 4. LOAD AND CLEAN COMPANIES TABLE
# ============================================
print("\n4. Loading assignee/company data...")
assignees_df = pd.read_csv(f'{raw_path}g_assignee_disambiguated.tsv', sep='\t', low_memory=False)
print(f"   Loaded {len(assignees_df):,} assignee records")

# Create companies table
companies = assignees_df[['assignee_id', 'disambig_assignee_organization']].copy()
companies.columns = ['company_id', 'name']

# Clean company names
companies['name'] = companies['name'].fillna('Unknown Organization')
companies = companies.drop_duplicates(subset=['company_id'])
companies = companies.dropna(subset=['company_id'])

print(f"   Unique companies: {len(companies):,}")

# Save
companies.to_csv(f'{clean_path}clean_companies.csv', index=False)
print(f"   ✓ Saved to {clean_path}clean_companies.csv")

# ============================================
# 5. CREATE RELATIONSHIPS TABLES
# ============================================
print("\n5. Creating relationships tables...")

# Patent-Inventor relationships
inventor_rels = inventors_df[['patent_id', 'inventor_id']].copy()
inventor_rels = inventor_rels.dropna()
inventor_rels = inventor_rels.drop_duplicates()

# Patent-Company relationships
company_rels = assignees_df[['patent_id', 'assignee_id']].copy()
company_rels.columns = ['patent_id', 'company_id']
company_rels = company_rels.dropna()
company_rels = company_rels.drop_duplicates()

print(f"   Patent-Inventor links: {len(inventor_rels):,}")
print(f"   Patent-Company links: {len(company_rels):,}")

# Save relationships
inventor_rels.to_csv(f'{clean_path}clean_inventor_relationships.csv', index=False)
company_rels.to_csv(f'{clean_path}clean_company_relationships.csv', index=False)
print(f"   ✓ Saved relationship files")

# ============================================
# 6. CREATE SQL DATABASE
# ============================================
print("\n6. Creating SQLite database...")
conn = sqlite3.connect('data/patent_db.sqlite')

# Create tables
conn.execute('DROP TABLE IF EXISTS patents')
conn.execute('DROP TABLE IF EXISTS inventors')
conn.execute('DROP TABLE IF EXISTS companies')
conn.execute('DROP TABLE IF EXISTS patent_inventors')
conn.execute('DROP TABLE IF EXISTS patent_companies')

# Patents table
conn.execute('''
    CREATE TABLE patents (
        patent_id INTEGER PRIMARY KEY,
        title TEXT,
        abstract TEXT,
        filing_date DATE,
        year INTEGER
    )
''')

# Inventors table (now with country)
conn.execute('''
    CREATE TABLE inventors (
        inventor_id INTEGER PRIMARY KEY,
        name TEXT,
        country TEXT
    )
''')

# Companies table
conn.execute('''
    CREATE TABLE companies (
        company_id INTEGER PRIMARY KEY,
        name TEXT
    )
''')

# Patent-Inventor relationship table
conn.execute('''
    CREATE TABLE patent_inventors (
        patent_id INTEGER,
        inventor_id INTEGER,
        FOREIGN KEY (patent_id) REFERENCES patents(patent_id),
        FOREIGN KEY (inventor_id) REFERENCES inventors(inventor_id)
    )
''')

# Patent-Company relationship table
conn.execute('''
    CREATE TABLE patent_companies (
        patent_id INTEGER,
        company_id INTEGER,
        FOREIGN KEY (patent_id) REFERENCES patents(patent_id),
        FOREIGN KEY (company_id) REFERENCES companies(company_id)
    )
''')

# Insert data
patents.to_sql('patents', conn, if_exists='replace', index=False)
inventors.to_sql('inventors', conn, if_exists='replace', index=False)
companies.to_sql('companies', conn, if_exists='replace', index=False)
inventor_rels.to_sql('patent_inventors', conn, if_exists='replace', index=False)
company_rels.to_sql('patent_companies', conn, if_exists='replace', index=False)

conn.close()
print("   ✓ Database created with 5 tables")

# ============================================
# 7. SUMMARY
# ============================================
print("\n" + "=" * 60)
print("CLEANING COMPLETE!")
print("=" * 60)
print(f"\nSummary:")
print(f"  - Patents: {len(patents):,}")
print(f"  - Inventors: {len(inventors):,}")
print(f"  - Companies: {len(companies):,}")
print(f"  - Patent-Inventor links: {len(inventor_rels):,}")
print(f"  - Patent-Company links: {len(company_rels):,}")

# Show top countries (preview for Q3)
print("\nTop 5 Countries (Preview for Q3):")
country_counts = inventors['country'].value_counts().head(5)
for country, count in country_counts.items():
    print(f"  - {country}: {count:,} inventors")

print("\nFiles created:")
print(f"  - {clean_path}clean_patents.csv")
print(f"  - {clean_path}clean_inventors.csv")
print(f"  - {clean_path}clean_companies.csv")
print(f"  - data/patent_db.sqlite")

print("\n✓ STEP 3 COMPLETE!")
print("\nNext: STEP 4 - Run SQL Queries (Q1-Q7)")