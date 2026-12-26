
import pandas as pd
import os

# Find project folder
project_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

processed_folder = os.path.join(
    project_folder, "data", "processed"
)

# Read delivered, non-test orders
file_path = os.path.join(
    processed_folder, "orders_delivered_clean.csv"
)

orders = pd.read_csv(file_path)

# Convert timestamp column
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"]
)

# Filter orders since launch
launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

launch_orders = orders[
    orders["created_at_ist"] >= launch_date
].copy()

print("========== CORE BUSINESS METRICS ==========")

# 1. Total delivered orders
print("\n1. Total delivered non-test orders:")
print(len(orders))

print("\nDelivered orders since launch:")
print(len(launch_orders))

# 2. Night order share since launch
night_orders = launch_orders[
    launch_orders["is_night"] == True
]

day_orders = launch_orders[
    launch_orders["is_night"] == False
]

night_share = (
    len(night_orders) / len(launch_orders) * 100
)

print("\n2. Night order share since launch:")
print("Night orders:", len(night_orders))
print("Day orders:", len(day_orders))
print("Night share:", round(night_share, 2), "%")

# 3. AOV for night and day orders
night_aov = night_orders["gmv"].mean()
day_aov = day_orders["gmv"].mean()

print("\n3. Average Order Value (AOV):")
print("Night AOV: Rs.", round(night_aov, 2))
print("Day AOV: Rs.", round(day_aov, 2))

# 4. On-time delivery percentage
launch_orders["is_on_time"] = (
    launch_orders["delivered_minutes"]
    <= launch_orders["promised_minutes"]
)

on_time_summary = (
    launch_orders.groupby("is_night")["is_on_time"]
    .agg(["sum", "count", "mean"])
)

print("\n4. On-time delivery summary:")
print(on_time_summary)

print("\nOn-time percentage:")
print(
    (on_time_summary["mean"] * 100).round(2)
)

print("\n========== ANALYSIS COMPLETED ==========")
