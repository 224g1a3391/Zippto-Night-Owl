
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# Load results
basic = pd.read_csv(
    PROCESSED_DIR / "experiment_basic_metrics.csv",
    index_col=0
)

profit = pd.read_csv(
    PROCESSED_DIR / "experiment_profitability.csv",
    index_col=0
)

weekly = pd.read_csv(
    PROCESSED_DIR / "experiment_weekly_trend.csv"
)

# --------------------------------------------------
# 1. Variable contribution per assigned user
# --------------------------------------------------

profit["variable_contribution_per_assigned_user"] = (
    profit["variable_contribution"] /
    profit["assigned_users"]
)

profit["fully_loaded_contribution_per_assigned_user"] = (
    profit["total_contribution"] /
    profit["assigned_users"]
)

# --------------------------------------------------
# 2. Compare experiment groups
# --------------------------------------------------

control = profit.loc["control"]
free = profit.loc["free_delivery"]

variable_difference = (
    free["variable_contribution_per_assigned_user"]
    - control["variable_contribution_per_assigned_user"]
)

fully_loaded_difference = (
    free["fully_loaded_contribution_per_assigned_user"]
    - control["fully_loaded_contribution_per_assigned_user"]
)

frequency_lift = (
    free["orders_per_assigned_user"] /
    control["orders_per_assigned_user"] - 1
) * 100

# --------------------------------------------------
# 3. Weekly lift summary
# --------------------------------------------------

weekly_lift = weekly.pivot(
    index="week_number",
    columns="experiment_group",
    values="orders_per_assigned_user"
)

weekly_lift["lift_pct"] = (
    weekly_lift["free_delivery"] /
    weekly_lift["control"] - 1
) * 100

# --------------------------------------------------
# 4. Print final findings
# --------------------------------------------------

print("\n========== FINAL EXPERIMENT SUMMARY ==========")

print("\nAssigned users:")
print("Control:", int(control["assigned_users"]))
print("Free delivery:", int(free["assigned_users"]))

print("\nNight orders:")
print("Control:", int(control["delivered_night_orders"]))
print("Free delivery:", int(free["delivered_night_orders"]))

print("\nFrequency lift:")
print(f"{frequency_lift:.2f}%")

print("\nVariable contribution per assigned user:")
print(
    f"Control: ₹{control['variable_contribution_per_assigned_user']:.2f}"
)
print(
    f"Free delivery: ₹{free['variable_contribution_per_assigned_user']:.2f}"
)
print(f"Difference: ₹{variable_difference:.2f}")

print("\nFully loaded contribution per assigned user:")
print(
    f"Control: ₹{control['fully_loaded_contribution_per_assigned_user']:.2f}"
)
print(
    f"Free delivery: ₹{free['fully_loaded_contribution_per_assigned_user']:.2f}"
)
print(f"Difference: ₹{fully_loaded_difference:.2f}")

print("\nWeekly lift:")
print(weekly_lift.round(2).to_string())

print("\n========== BUSINESS CONCLUSION ==========")

print(
    "Free delivery increased night order frequency, "
    "but reduced variable and fully loaded contribution "
    "per assigned user."
)

print(
    "Conversion and AOV did not show statistically "
    "significant improvements in the earlier tests."
)

print(
    "The weekly order-frequency advantage declined "
    "over the experiment period."
)

print(
    "A blanket free-delivery policy is not supported "
    "by the current experiment economics."
)

# Save
profit.to_csv(
    PROCESSED_DIR / "experiment_final_summary.csv"
)

weekly_lift.reset_index().to_csv(
    PROCESSED_DIR / "experiment_weekly_lift_final.csv",
    index=False
)

print("\nSaved final experiment summary.")
