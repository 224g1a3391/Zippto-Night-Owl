
from pathlib import Path
import json
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

assignment = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

orders = pd.read_csv(
    PROCESSED_DIR / "orders_delivered_clean.csv"
)

# Select delivered night orders since launch
night = orders[
    (orders["since_launch"] == True) &
    (orders["is_night"] == True)
].copy()

night = night.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

print("\n========== COST FILE STRUCTURE ==========")

# Inspect cost_sheet.json
cost_path = RAW_DIR / "cost_sheet.json"

with open(cost_path, "r", encoding="utf-8") as file:
    costs = json.load(file)

print("\nCost sheet JSON:")
print(json.dumps(costs, indent=2))

# Inspect rider cost by hour
rider_cost = pd.read_csv(
    RAW_DIR / "cost_rider_by_hour.csv"
)

print("\nRider cost columns:")
print(rider_cost.columns.tolist())

print("\nRider cost sample:")
print(rider_cost.head(10).to_string(index=False))

# Inspect experiment group economics
print("\n========== DELIVERY FEE AND DISCOUNT ==========")

summary = night.groupby("experiment_group").agg(
    delivered_orders=("order_id", "count"),
    customers=("customer_id", "nunique"),
    total_gmv=("gmv", "sum"),
    average_gmv=("gmv", "mean"),
    total_discount=("discount", "sum"),
    average_discount=("discount", "mean"),
    total_delivery_fee=("delivery_fee", "sum"),
    average_delivery_fee=("delivery_fee", "mean"),
    zero_delivery_fee_orders=(
        "delivery_fee",
        lambda x: (x == 0).sum()
    )
)

summary["zero_delivery_fee_pct"] = (
    summary["zero_delivery_fee_orders"] /
    summary["delivered_orders"] * 100
)

print(summary.round(2).to_string())

print("\n========== PROMO CODE DISTRIBUTION ==========")

print(
    night.groupby(
        ["experiment_group", "promo_code"],
        dropna=False
    ).size().to_string()
)

print("\n========== EXPERIMENT GROUP CHECK ==========")

print(
    night.groupby("experiment_group")["delivery_fee"]
    .describe()
    .round(2)
)

print("\nCost inspection completed.")
