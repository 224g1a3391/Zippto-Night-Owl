
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

stores = pd.read_csv(RAW_DIR / "stores.csv")

print("\n========== STORE DATA ==========")
print("Shape:", stores.shape)
print("Columns:", stores.columns.tolist())

print("\nFirst 10 stores:")
print(stores.head(10).to_string(index=False))

print("\n========== NIGHT ENABLED CHECK ==========")

for column in stores.columns:
    if "night" in column.lower():
        print(f"\nColumn: {column}")
        print(stores[column].value_counts(dropna=False).to_string())

print("\n========== STORES BY CITY ==========")

if "city" in stores.columns:
    print(stores.groupby("city").size().to_string())

print("\nStore inspection completed.")
