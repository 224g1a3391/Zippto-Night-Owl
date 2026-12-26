
import pandas as pd
import json
from pathlib import Path

# Project folders
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
PROCESSED = DATA / "processed"
RAW = DATA / "raw"

# Load files
orders = pd.read_csv(PROCESSED / "orders_delivered_clean.csv")
stores = pd.read_csv(RAW / "stores.csv")
rider_costs = pd.read_csv(RAW / "cost_rider_by_hour.csv")

with open(RAW / "cost_sheet.json", "r", encoding="utf-8") as f:
    costs = json.load(f)

# Keep since-launch orders
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

orders = orders[
    (orders["created_at_ist"] >= launch_date)
    & (orders["is_test"] == False)
].copy()

# Add hour and calendar date
orders["order_hour"] = orders["created_at_ist"].dt.hour
orders["order_date"] = orders["created_at_ist"].dt.date

# Merge rider costs
orders = orders.merge(
    rider_costs,
    left_on="order_hour",
    right_on="hour",
    how="left"
)

# Merge store information
orders = orders.merge(
    stores[["store_id", "city", "night_enabled"]],
    on="store_id",
    how="left",
    suffixes=("", "_store")
)

# Use cleaned order city
if "city_store" in orders.columns:
    orders.drop(columns=["city_store"], inplace=True)

# Cost assumptions
goods_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]
night_store_cost = costs["night_store_cost_per_store_per_night_inr"]

# Calculate variable contribution
orders["goods_margin"] = (
    orders["gmv"] - orders["discount"]
) * goods_margin

orders["rider_cost"] = (
    orders["rider_cost_per_order"]
)

orders["packaging_cost"] = packaging_cost

orders["variable_contribution"] = (
    orders["goods_margin"]
    + orders["delivery_fee"]
    - orders["rider_cost"]
    - orders["packaging_cost"]
)

# Night orders are 00:00 to 03:59
orders["hour_band"] = pd.cut(
    orders["order_hour"],
    bins=[-1, 3, 9, 16, 23],
    labels=[
        "Night (00-03)",
        "Morning (04-09)",
        "Day (10-16)",
        "Evening (17-23)"
    ]
)

# Calculate the full calendar-night period
first_date = orders["created_at_ist"].min().normalize()
last_date = orders["created_at_ist"].max().normalize()
calendar_nights = len(pd.date_range(first_date, last_date, freq="D"))

# Include every night-enabled store, including store-nights with zero orders
night_stores = stores[stores["night_enabled"] == True].copy()

night_stores["city"] = night_stores["city"].str.strip()

city_store_counts = (
    night_stores.groupby("city")["store_id"]
    .nunique()
)

city_night_orders = (
    orders[orders["order_hour"] < 4]
    .groupby("city")
    .size()
)

city_fixed_cost = (
    city_store_counts * calendar_nights * night_store_cost
)

# Allocate each city's entire fixed night-store cost
# across that city's night orders.
city_store_cost_per_order = (
    city_fixed_cost / city_night_orders
)

orders["allocated_store_cost"] = 0.0

night_mask = orders["order_hour"] < 4

orders.loc[night_mask, "allocated_store_cost"] = (
    orders.loc[night_mask, "city"]
    .map(city_store_cost_per_order)
    .fillna(0)
)

orders["fully_loaded_contribution"] = (
    orders["variable_contribution"]
    - orders["allocated_store_cost"]
)

# Summary function
def make_summary(data, group_columns):
    result = data.groupby(
        group_columns,
        observed=True
    ).agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        discounts=("discount", "sum"),
        goods_margin=("goods_margin", "sum"),
        delivery_fee=("delivery_fee", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        store_cost=("allocated_store_cost", "sum"),
        variable_contribution=("variable_contribution", "sum"),
        total_contribution=("fully_loaded_contribution", "sum")
    ).reset_index()

    result["contribution_per_order"] = (
        result["total_contribution"] / result["orders"]
    )

    return result


# 1. Contribution by city and hour band
by_city_band = make_summary(
    orders,
    ["city", "hour_band"]
)

# 2. Contribution by city and exact hour
by_city_hour = make_summary(
    orders,
    ["city", "order_hour"]
)

# 3. Overall contribution by city
by_city = make_summary(
    orders,
    ["city"]
)

# Save outputs
by_city_band.to_csv(
    PROCESSED / "unit_economics_city_hour_band.csv",
    index=False
)

by_city_hour.to_csv(
    PROCESSED / "unit_economics_city_hour.csv",
    index=False
)

by_city.to_csv(
    PROCESSED / "unit_economics_city.csv",
    index=False
)

# Print results
print("\n========== CONTRIBUTION BY CITY AND HOUR BAND ==========")
print(by_city_band.round(2).to_string(index=False))

print("\n========== CONTRIBUTION BY CITY ==========")
print(by_city.round(2).to_string(index=False))

print("\n========== CONTRIBUTION BY CITY AND EXACT HOUR ==========")
print(by_city_hour.round(2).to_string(index=False))

print("\n========== COST VALIDATION ==========")
print("Calendar nights:", calendar_nights)
print("Night-enabled stores:", len(night_stores))
print("Total night store fixed cost: ₹", round(city_fixed_cost.sum(), 2))
print("Night orders:", int(night_mask.sum()))
print(
    "Allocated night store cost: ₹",
    round(orders["allocated_store_cost"].sum(), 2)
)

print("\nSaved all three unit economics reports.")
