
from pathlib import Path
import numpy as np
import pandas as pd

# --------------------------------------------------
# 1. Load data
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

# Parse timestamps
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

LAUNCH_DATE = pd.Timestamp(
    "2026-09-28",
    tz="Asia/Kolkata"
)

# --------------------------------------------------
# 2. Select delivered night orders since launch
# --------------------------------------------------

night = orders[
    (orders["since_launch"] == True) &
    (orders["is_night"] == True)
].copy()

night = night.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

# Week 1 = first 7 days from launch
night["week_number"] = (
    (night["created_at_ist"] - LAUNCH_DATE)
    .dt.days // 7 + 1
).astype(int)

print("\n========== WEEKLY DATA RANGE ==========")
print("First order:", night["created_at_ist"].min())
print("Last order:", night["created_at_ist"].max())
print("Number of weeks:", night["week_number"].nunique())

# --------------------------------------------------
# 3. Create all assigned users for every week
# --------------------------------------------------

weeks = sorted(night["week_number"].unique())

groups = ["control", "free_delivery"]

complete_index = pd.MultiIndex.from_product(
    [groups, weeks],
    names=["experiment_group", "week_number"]
)

# Number of assigned users in each group
assigned_counts = assignment.groupby(
    "experiment_group"
)["customer_id"].nunique()

# --------------------------------------------------
# 4. Weekly orders, conversion and AOV
# --------------------------------------------------

weekly = night.groupby(
    ["experiment_group", "week_number"]
).agg(
    night_orders=("order_id", "count"),
    customers_with_orders=("customer_id", "nunique"),
    total_gmv=("gmv", "sum")
)

weekly = weekly.reindex(complete_index, fill_value=0).reset_index()

weekly["assigned_users"] = weekly[
    "experiment_group"
].map(assigned_counts)

weekly["orders_per_assigned_user"] = (
    weekly["night_orders"] / weekly["assigned_users"]
)

weekly["weekly_conversion_pct"] = (
    weekly["customers_with_orders"] /
    weekly["assigned_users"] * 100
)

weekly["night_aov"] = np.where(
    weekly["night_orders"] > 0,
    weekly["total_gmv"] / weekly["night_orders"],
    np.nan
)

# --------------------------------------------------
# 5. Calculate weekly user-level confidence intervals
# --------------------------------------------------

# Include zero-order users in each week's calculation.
weekly_user_counts = night.groupby(
    ["week_number", "experiment_group", "customer_id"]
).size().rename("orders").reset_index()

ci_rows = []

for week in weeks:
    for group in groups:
        group_users = assignment[
            assignment["experiment_group"] == group
        ]["customer_id"]

        counts = (
            weekly_user_counts[
                (weekly_user_counts["week_number"] == week) &
                (weekly_user_counts["experiment_group"] == group)
            ]
            .set_index("customer_id")["orders"]
            .reindex(group_users, fill_value=0)
        )

        mean = counts.mean()
        se = counts.std(ddof=1) / np.sqrt(len(counts))

        ci_rows.append({
            "week_number": week,
            "experiment_group": group,
            "orders_per_user_ci_low": mean - 1.96 * se,
            "orders_per_user_ci_high": mean + 1.96 * se
        })

ci = pd.DataFrame(ci_rows)

weekly = weekly.merge(
    ci,
    on=["week_number", "experiment_group"],
    how="left"
)

# --------------------------------------------------
# 6. Compare free delivery with control each week
# --------------------------------------------------

pivot = weekly.pivot(
    index="week_number",
    columns="experiment_group",
    values="orders_per_assigned_user"
)

pivot["absolute_lift"] = (
    pivot["free_delivery"] - pivot["control"]
)

pivot["lift_pct"] = np.where(
    pivot["control"] > 0,
    (pivot["free_delivery"] / pivot["control"] - 1) * 100,
    np.nan
)

print("\n========== WEEKLY EXPERIMENT RESULTS ==========")

print(
    weekly[
        [
            "week_number",
            "experiment_group",
            "assigned_users",
            "night_orders",
            "customers_with_orders",
            "orders_per_assigned_user",
            "weekly_conversion_pct",
            "night_aov",
            "orders_per_user_ci_low",
            "orders_per_user_ci_high"
        ]
    ].round(3).to_string(index=False)
)

print("\n========== WEEKLY FREE DELIVERY LIFT ==========")
print(pivot.round(4).to_string())

# --------------------------------------------------
# 7. Compare early and later experiment periods
# --------------------------------------------------

early = weekly[weekly["week_number"].isin([1, 2])]
later = weekly[weekly["week_number"] >= 3]

print("\n========== EARLY VS LATER PERIOD ==========")

for period_name, period_data in [
    ("Early (Weeks 1-2)", early),
    ("Later (Week 3 onward)", later)
]:
    print(f"\n{period_name}")

    result = period_data.groupby(
        "experiment_group"
    ).agg(
        total_orders=("night_orders", "sum"),
        assigned_users=("assigned_users", "first"),
        weeks=("week_number", "nunique")
    )

    result["orders_per_user_per_week"] = (
        result["total_orders"] /
        result["assigned_users"] /
        result["weeks"]
    )

    print(result.round(4))

# --------------------------------------------------
# 8. Save results
# --------------------------------------------------

weekly_file = PROCESSED_DIR / "experiment_weekly_trend.csv"
lift_file = PROCESSED_DIR / "experiment_weekly_lift.csv"

weekly.to_csv(weekly_file, index=False)
pivot.reset_index().to_csv(lift_file, index=False)

print("\nSaved:")
print(weekly_file)
print(lift_file)

print("\nWeekly experiment analysis completed.")
