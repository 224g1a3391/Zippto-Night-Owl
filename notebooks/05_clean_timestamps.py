
import pandas as pd
import os

project_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

processed_folder = os.path.join(
    project_folder, "data", "processed"
)

file_path = os.path.join(
    processed_folder, "orders_city_cleaned.csv"
)

orders = pd.read_csv(file_path)

print("Total rows:", len(orders))

# Convert app timestamps from IST text to IST-aware timestamps
app_mask = orders["source_system"] == "app"

app_times = (
    pd.to_datetime(
        orders.loc[app_mask, "created_at"],
        errors="coerce"
    ).dt.tz_localize("Asia/Kolkata")
)

# Convert legacy POS timestamps from UTC to IST
legacy_mask = orders["source_system"] == "legacy_pos"

legacy_times = (
    pd.to_datetime(
        orders.loc[legacy_mask, "created_at"],
        errors="coerce",
        utc=True
    ).dt.tz_convert("Asia/Kolkata")
)

# Combine both timestamp groups into one IST column
orders["created_at_ist"] = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

orders.loc[app_mask, "created_at_ist"] = app_times
orders.loc[legacy_mask, "created_at_ist"] = legacy_times

# Validation
print("\nTimestamp conversion results:")
print("App records:", app_mask.sum())
print("Legacy POS records:", legacy_mask.sum())
print("Missing IST timestamps:", orders["created_at_ist"].isna().sum())

print("\nFirst 5 converted timestamps:")
print(orders[
    ["source_system", "created_at", "created_at_ist"]
].head())

# Save output
output_path = os.path.join(
    processed_folder, "orders_timestamp_cleaned.csv"
)

orders.to_csv(output_path, index=False)

print("\nRows after cleaning:", len(orders))
print("Cleaned timestamp file saved successfully!")
