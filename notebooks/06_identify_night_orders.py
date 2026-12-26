
import pandas as pd
import os

# Find project folder
project_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

processed_folder = os.path.join(
    project_folder, "data", "processed"
)

# Read timestamp-cleaned data
file_path = os.path.join(
    processed_folder, "orders_timestamp_cleaned.csv"
)

orders = pd.read_csv(file_path)

# Convert IST timestamp column back to timezone-aware datetime
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    errors="coerce"
)

print("Total orders:", len(orders))

# Extract hour from IST timestamp
orders["order_hour"] = orders["created_at_ist"].dt.hour

# Night orders: 12 AM to before 4 AM
orders["is_night"] = (
    orders["order_hour"].between(0, 3)
)

# Launch date: 28 September 2026, 12 AM IST
launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

# Identify orders since launch
orders["since_launch"] = (
    orders["created_at_ist"] >= launch_date
)

# Print results
print("\nNight order analysis:")
print("Night orders:", orders["is_night"].sum())
print("Day orders:", (~orders["is_night"]).sum())

print("\nLaunch period analysis:")
print("Orders since launch:", orders["since_launch"].sum())
print("Orders before launch:", (~orders["since_launch"]).sum())

print("\nNight orders since launch:")
print(
    orders[
        (orders["is_night"]) &
        (orders["since_launch"])
    ].shape[0]
)

# Check night order hours
print("\nOrder counts by hour:")
print(
    orders["order_hour"]
    .value_counts()
    .sort_index()
)

# Save results
output_path = os.path.join(
    processed_folder,
    "orders_with_night_flags.csv"
)

orders.to_csv(output_path, index=False)

print("\nRows after analysis:", len(orders))
print("File saved successfully!")
