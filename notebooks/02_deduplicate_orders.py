
import pandas as pd
import os

# 1. Find project folders
project_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

raw_folder = os.path.join(project_folder, "data", "raw")
processed_folder = os.path.join(project_folder, "data", "processed")

# Create processed folder if it does not exist
os.makedirs(processed_folder, exist_ok=True)

# 2. Load original orders
orders = pd.read_csv(
    os.path.join(raw_folder, "orders.csv")
)

print("Original rows:", len(orders))

# 3. Create a helper column for source priority
# App gets priority over legacy_pos
orders["source_priority"] = orders["source_system"].map({
    "app": 0,
    "legacy_pos": 1
})

# 4. Sort so preferred records come first
orders = orders.sort_values(
    by=["order_id", "source_priority"]
)

# 5. Remove repeated order IDs, keeping one record
clean_orders = orders.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

# 6. Remove temporary helper column
clean_orders = clean_orders.drop(
    columns=["source_priority"]
)

# 7. Save the deduplicated dataset
output_path = os.path.join(
    processed_folder,
    "orders_deduplicated.csv"
)

clean_orders.to_csv(output_path, index=False)

# 8. Display cleaning results
print("\nDUPLICATE CLEANING RESULTS")
print("Original rows:", len(orders))
print("Cleaned rows:", len(clean_orders))
print("Duplicate rows removed:", len(orders) - len(clean_orders))
print("Unique order IDs:", clean_orders["order_id"].nunique())
print("Remaining duplicate IDs:",
      clean_orders["order_id"].duplicated().sum())

print("\nSaved file:", output_path)
