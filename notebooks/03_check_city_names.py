
import pandas as pd
import os

# Find project folders
project_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

raw_folder = os.path.join(project_folder, "data", "raw")
processed_folder = os.path.join(project_folder, "data", "processed")

# Load deduplicated orders and stores
orders = pd.read_csv(
    os.path.join(processed_folder, "orders_deduplicated.csv")
)

stores = pd.read_csv(
    os.path.join(raw_folder, "stores.csv")
)

# Display city names in orders
print("CITY NAMES IN ORDERS:")
print(orders["city"].value_counts().sort_index())

# Display stores file columns
print("\nSTORES FILE COLUMNS:")
print(stores.columns.tolist())

# Find possible city column in stores
city_columns = [
    col for col in stores.columns
    if "city" in col.lower()
]

for col in city_columns:
    print(f"\nCITY NAMES IN STORES ({col}):")
    print(stores[col].value_counts(dropna=False).sort_index())

print("\nTOTAL UNIQUE ORDER CITIES:",
      orders["city"].nunique())
