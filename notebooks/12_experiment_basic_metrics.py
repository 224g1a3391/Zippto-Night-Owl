
from pathlib import Path
import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# Load files
assignment = pd.read_csv(RAW_DIR / "experiment_assignment.csv")
customers = pd.read_csv(RAW_DIR / "customers.csv")
orders = pd.read_csv(PROCESSED_DIR / "orders_delivered_clean.csv")

# --------------------------------------------------
# 1. Prepare experiment users
# --------------------------------------------------

experiment = assignment.merge(
    customers[["customer_id", "city", "signup_date"]],
    on="customer_id",
    how="left"
)

print("\n========== RANDOMISATION CHECK ==========")

print("\nUsers in each experiment group:")
print(experiment["experiment_group"].value_counts())

print("\nCity distribution by experiment group (%):")
city_distribution = pd.crosstab(
    experiment["city"],
    experiment["experiment_group"],
    normalize="columns"
) * 100

print(city_distribution.round(2))

print("\nMissing customer city values:", experiment["city"].isna().sum())

# --------------------------------------------------
# 2. Select night orders since launch
# --------------------------------------------------

night_orders = orders[
    (orders["since_launch"] == True) &
    (orders["is_night"] == True)
].copy()

# Keep only customers assigned to the experiment
night_orders = night_orders.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

print("\n========== NIGHT ORDER CHECK ==========")
print("Total delivered night orders:", len(night_orders))
print("Unique customers with night orders:",
      night_orders["customer_id"].nunique())

# --------------------------------------------------
# 3. Create one row for every assigned user
# --------------------------------------------------

user_orders = night_orders.groupby("customer_id").agg(
    night_orders=("order_id", "count"),
    total_gmv=("gmv", "sum"),
    average_order_value=("gmv", "mean")
).reset_index()

user_data = experiment.merge(
    user_orders,
    on="customer_id",
    how="left"
)

user_data["night_orders"] = user_data["night_orders"].fillna(0)
user_data["total_gmv"] = user_data["total_gmv"].fillna(0)
user_data["converted"] = user_data["night_orders"] > 0

# --------------------------------------------------
# 4. Calculate experiment metrics
# --------------------------------------------------

summary = user_data.groupby("experiment_group").agg(
    assigned_users=("customer_id", "nunique"),
    users_with_night_orders=("converted", "sum"),
    total_night_orders=("night_orders", "sum"),
    total_gmv=("total_gmv", "sum"),
    total_users_gmv=("total_gmv", "mean")
)

summary["conversion_rate_pct"] = (
    summary["users_with_night_orders"] /
    summary["assigned_users"] * 100
)

summary["night_orders_per_user"] = (
    summary["total_night_orders"] /
    summary["assigned_users"]
)

# AOV is calculated only from delivered night orders
aov = night_orders.groupby("experiment_group")["gmv"].mean()

summary["night_aov"] = aov

print("\n========== EXPERIMENT RESULTS ==========")
print(summary.round(2))

# --------------------------------------------------
# 5. Calculate free-delivery lift
# --------------------------------------------------

control = summary.loc["control"]
free = summary.loc["free_delivery"]

conversion_lift = (
    (free["conversion_rate_pct"] -
     control["conversion_rate_pct"])
)

frequency_lift = (
    (free["night_orders_per_user"] /
     control["night_orders_per_user"] - 1) * 100
)

aov_lift = (
    (free["night_aov"] /
     control["night_aov"] - 1) * 100
)

print("\n========== FREE DELIVERY IMPACT ==========")

print(
    f"Control conversion: "
    f"{control['conversion_rate_pct']:.2f}%"
)

print(
    f"Free delivery conversion: "
    f"{free['conversion_rate_pct']:.2f}%"
)

print(
    f"Conversion difference: "
    f"{conversion_lift:.2f} percentage points"
)

print(f"Night order frequency lift: {frequency_lift:.2f}%")
print(f"Night AOV lift: {aov_lift:.2f}%")

# --------------------------------------------------
# 6. Save results
# --------------------------------------------------

output_file = PROCESSED_DIR / "experiment_basic_metrics.csv"
summary.to_csv(output_file)

user_data.to_csv(
    PROCESSED_DIR / "experiment_user_level.csv",
    index=False
)

print("\nSaved files:")
print(output_file)
print(PROCESSED_DIR / "experiment_user_level.csv")
print("\nExperiment basic analysis completed.")
