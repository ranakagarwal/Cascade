# Pandas is a library for working with tabular data.
# Convention: import it with the alias "pd" — everyone does this.
import pandas as pd

# A list of pack dictionaries — same structure you saw in 03_dicts.py:
packs = [
    {"pack_id": "PACK-001", "soh": 78.5, "chemistry": "NMC", "cycle_count": 1450},
    {"pack_id": "PACK-002", "soh": 92.1, "chemistry": "LFP", "cycle_count": 800},
    {"pack_id": "PACK-003", "soh": 45.3, "chemistry": "NCA", "cycle_count": 3200},
    {"pack_id": "PACK-004", "soh": 67.8, "chemistry": "NMC", "cycle_count": 2100},
    {"pack_id": "PACK-005", "soh": 88.2, "chemistry": "LFP", "cycle_count": 1100},
]

# Turn the list of dicts into a DataFrame — pandas' core data structure.
# A DataFrame is like a spreadsheet: rows and columns, with named columns.
df = pd.DataFrame(packs)

# Inspect the DataFrame:
print("The full DataFrame:")
print(df)

print(f"\nShape (rows, columns): {df.shape}")
print(f"Column names: {list(df.columns)}")

# Access a single column (returns a "Series"):
print("\nAll SoH values (just the soh column):")
print(df["soh"])

# Basic statistics on a column:
print(f"\nMean SoH: {df['soh'].mean():.2f}%")
print(f"Max SoH:  {df['soh'].max()}%")
print(f"Min SoH:  {df['soh'].min()}%")

# Filter rows: only packs with SoH >= 80
healthy = df[df["soh"] >= 80]
print(f"\nHealthy packs (SoH >= 80%): {len(healthy)} out of {len(df)}")
print(healthy)

# Define a grading function (same logic as 04_functions.py):
def grade_pack(soh):
    if soh >= 80:
        return "A"
    elif soh >= 60:
        return "B"
    elif soh >= 40:
        return "C"
    else:
        return "D"

# Apply the function to every row's SoH and store as a new column:
df["grade"] = df["soh"].apply(grade_pack)

print("\nDataFrame with a new computed 'grade' column:")
print(df)

# Count how many packs got each grade:
print("\nGrade distribution:")
print(df["grade"].value_counts())

# Save the DataFrame to a CSV file:
df.to_csv("packs.csv", index=False)
print("\nSaved to packs.csv — check your file sidebar in Cursor.")