import pandas as pd

print("INSPECTING ALL DATA FILES")
print("=" * 50)

# List of all your files
files = [
    'g_patent.tsv',
    'g_application.tsv', 
    'g_attorney_disambiguated.tsv',
    'g_gov_interest.tsv',
    'g_gov_interest_contracts.tsv'
]

for file in files:
    print(f"\nChecking: {file}")
    print("-" * 40)
    try:
        df = pd.read_csv(f'data/raw/{file}', sep='\t', nrows=3)
        print(f"Columns ({len(df.columns)} columns):")
        for col in df.columns:
            print(f"  - {col}")
    except Exception as e:
        print(f"Error: {e}")
    print()

print("=" * 50)
print("Inspection complete!")