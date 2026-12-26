
from pathlib import Path
import numpy as np
import pandas as pd
from statistics import NormalDist

# --------------------------------------------------
# 1. Load files
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

assignment = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

orders = pd.read_csv(
    PROCESSED_DIR / "orders_delivered_clean.csv"
)

stores = pd.read_csv(
    RAW_DIR / "stores.csv"
)

rider_costs = pd.read_csv(
    RAW_DIR / "cost_rider_by_hour.csv"
)

import json

with open(RAW_DIR / "cost_sheet.json", "r", encoding="utf-8") as f:
    cost_sheet = json.load(f)

GROSS_MARGIN = cost_sheet["gross_margin_on_goods"]
PACKAGING_COST = cost_sheet["packaging_cost_per_order"]
STORE_COST = cost_sheet["night_store_cost_per_store_per_night_inr"]

# --------------------------------------------------
# 2. Prepare delivered night orders
# --------------------------------------------------

orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

night = orders[
    (orders["since_launch"] == True) &
    (orders["is_night"] == True)
].copy()

night = night.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# Add night-enabled store information
night = night.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

if night["night_enabled"].isna().any():
    raise ValueError("Some night orders have no matching store information.")

if not night["night_enabled"].all():
    raise ValueError("A night order belongs to a store not marked night-enabled.")

# --------------------------------------------------
# 3. Calculate actual night operating costs
# --------------------------------------------------

night["order_date"] = night["created_at_ist"].dt.date

first_night = night["created_at_ist"].min().date()
last_night = night["created_at_ist"].max().date()

calendar_nights = len(
    pd.date_range(first_night, last_night, freq="D")
)

night_enabled_stores = stores[
    stores["night_enabled"] == True
]

number_of_night_stores = len(night_enabled_stores)

total_store_cost = (
    number_of_night_stores *
    calendar_nights *
    STORE_COST
)

total_night_orders = len(night)

# Allocate the full fixed store cost across delivered night orders.
# This also spreads the cost of zero-order store-nights across
# the orders that were actually delivered during the period.
fixed_cost_per_order = total_store_cost / total_night_orders

# --------------------------------------------------
# 4. Calculate variable contribution per order
# --------------------------------------------------

night = night.merge(
    rider_costs,
    left_on="order_hour",
    right_on="hour",
    how="left"
)

if night["rider_cost_per_order"].isna().any():
    raise ValueError("Rider cost missing for one or more order hours.")

night["goods_margin"] = (
    (night["gmv"] - night["discount"]) * GROSS_MARGIN
)

night["rider_cost"] = night["rider_cost_per_order"]

night["packaging_cost"] = PACKAGING_COST

night["contribution_before_store_cost"] = (
    night["goods_margin"]
    + night["delivery_fee"]
    - night["rider_cost"]
    - night["packaging_cost"]
)

night["allocated_store_cost"] = fixed_cost_per_order

night["contribution_after_store_cost"] = (
    night["contribution_before_store_cost"]
    - night["allocated_store_cost"]
)

# --------------------------------------------------
# 5. Calculate group-level profitability
# --------------------------------------------------

group_summary = night.groupby("experiment_group").agg(
    delivered_night_orders=("order_id", "count"),
    total_gmv=("gmv", "sum"),
    total_discount=("discount", "sum"),
    goods_margin=("goods_margin", "sum"),
    delivery_fee_revenue=("delivery_fee", "sum"),
    rider_cost=("rider_cost", "sum"),
    packaging_cost=("packaging_cost", "sum"),
    variable_contribution=("contribution_before_store_cost", "sum"),
    allocated_store_cost=("allocated_store_cost", "sum"),
    total_contribution=("contribution_after_store_cost", "sum")
)

group_summary["contribution_per_order"] = (
    group_summary["total_contribution"] /
    group_summary["delivered_night_orders"]
)

# --------------------------------------------------
# 6. Include every assigned user, including zero-order users
# --------------------------------------------------

user_margin = night.groupby("customer_id").agg(
    delivered_night_orders=("order_id", "count"),
    total_contribution=("contribution_after_store_cost", "sum")
)

user_data = assignment.merge(
    user_margin,
    on="customer_id",
    how="left"
)

user_data["delivered_night_orders"] = (
    user_data["delivered_night_orders"].fillna(0)
)

user_data["total_contribution"] = (
    user_data["total_contribution"].fillna(0)
)

user_summary = user_data.groupby("experiment_group").agg(
    assigned_users=("customer_id", "nunique"),
    total_contribution=("total_contribution", "sum"),
    contribution_per_assigned_user=("total_contribution", "mean"),
    orders_per_assigned_user=("delivered_night_orders", "mean")
)

group_summary = group_summary.join(
    user_summary[
        ["assigned_users", "contribution_per_assigned_user",
         "orders_per_assigned_user"]
    ]
)

# --------------------------------------------------
# 7. Compare groups with user-level bootstrap
# --------------------------------------------------

control = user_data[
    user_data["experiment_group"] == "control"
]["total_contribution"].to_numpy()

free = user_data[
    user_data["experiment_group"] == "free_delivery"
]["total_contribution"].to_numpy()

rng = np.random.default_rng(42)
bootstrap_differences = []

for _ in range(3000):
    control_sample = rng.choice(
        control, size=len(control), replace=True
    )
    free_sample = rng.choice(
        free, size=len(free), replace=True
    )

    bootstrap_differences.append(
        free_sample.mean() - control_sample.mean()
    )

ci_low, ci_high = np.percentile(
    bootstrap_differences,
    [2.5, 97.5]
)

difference = free.mean() - control.mean()

# Welch comparison using user-level contribution
se = np.sqrt(
    control.var(ddof=1) / len(control)
    + free.var(ddof=1) / len(free)
)

z = difference / se if se > 0 else 0
p_value = 2 * (
    1 - NormalDist().cdf(abs(z))
)

# --------------------------------------------------
# 8. Print results
# --------------------------------------------------

print("\n========== NIGHT COST ASSUMPTIONS ==========")
print("Night-enabled stores:", number_of_night_stores)
print("Calendar nights:", calendar_nights)
print(f"Cost per store per night: ₹{STORE_COST:,.2f}")
print(f"Total fixed night store cost: ₹{total_store_cost:,.2f}")
print("Delivered night orders:", total_night_orders)
print(f"Allocated store cost per order: ₹{fixed_cost_per_order:.2f}")

print("\n========== EXPERIMENT PROFITABILITY ==========")
print(group_summary.round(2).to_string())

print("\n========== CONTRIBUTION PER ORDER ==========")
for group in ["control", "free_delivery"]:
    print(
        f"{group}: ₹"
        f"{group_summary.loc[group, 'contribution_per_order']:.2f}"
    )

print("\n========== CONTRIBUTION PER ASSIGNED USER ==========")
for group in ["control", "free_delivery"]:
    print(
        f"{group}: ₹"
        f"{group_summary.loc[group, 'contribution_per_assigned_user']:.2f}"
    )

print("\n========== FREE DELIVERY VS CONTROL ==========")
print(f"Difference per assigned user: ₹{difference:.2f}")
print(f"95% bootstrap CI: ₹{ci_low:.2f} to ₹{ci_high:.2f}")
print(f"Welch test statistic: {z:.4f}")
print(f"Two-sided p-value (normal approximation): {p_value:.6f}")

print("\n========== INTERPRETATION ==========")
if difference > 0 and ci_low > 0:
    print("Free delivery has higher contribution per assigned user.")
elif difference < 0 and ci_high < 0:
    print("Free delivery has lower contribution per assigned user.")
else:
    print("The contribution difference is not statistically conclusive.")

# --------------------------------------------------
# 9. Save outputs
# --------------------------------------------------

group_summary.to_csv(
    PROCESSED_DIR / "experiment_profitability.csv"
)

user_data.to_csv(
    PROCESSED_DIR / "experiment_user_profitability.csv",
    index=False
)

night.to_csv(
    PROCESSED_DIR / "experiment_order_profitability.csv",
    index=False
)

print("\nSaved:")
print(PROCESSED_DIR / "experiment_profitability.csv")
print(PROCESSED_DIR / "experiment_user_profitability.csv")
print(PROCESSED_DIR / "experiment_order_profitability.csv")

print("\nExperiment profitability analysis completed.")
