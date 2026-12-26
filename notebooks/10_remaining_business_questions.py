
import pandas as pd
import json
from pathlib import Path

# --------------------------------------------------
# FILE PATHS AND SETTINGS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

PROCESSED_DIR = DATA_DIR / "processed"
RAW_DIR = DATA_DIR / "raw"

LAUNCH_DATE = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

delivered = pd.read_csv(
    PROCESSED_DIR / "orders_delivered_clean.csv"
)

refunded = pd.read_csv(
    PROCESSED_DIR / "orders_refunded_clean.csv"
)

stores = pd.read_csv(RAW_DIR / "stores.csv")
customers = pd.read_csv(RAW_DIR / "customers.csv")
experiment = pd.read_csv(RAW_DIR / "experiment_assignment.csv")
rider_costs = pd.read_csv(RAW_DIR / "cost_rider_by_hour.csv")

with open(RAW_DIR / "cost_sheet.json", "r") as file:
    costs = json.load(file)

# --------------------------------------------------
# PREPARE ORDER DATA
# --------------------------------------------------

for df in [delivered, refunded]:
    df["created_at_ist"] = pd.to_datetime(
        df["created_at_ist"],
        errors="coerce"
    )

    df["order_date"] = df["created_at_ist"].dt.date
    df["order_hour"] = df["created_at_ist"].dt.hour

    # Night means 00:00 to 03:59 IST.
    # 04:00 onwards is day.
    df["is_night"] = df["order_hour"].isin([0, 1, 2, 3])

    df["since_launch"] = (
        df["created_at_ist"] >= LAUNCH_DATE
    )

# Delivered orders since launch
d = delivered[delivered["since_launch"]].copy()

# --------------------------------------------------
# LINK REFUNDS TO ORIGINAL ORDERS
# --------------------------------------------------

d["base_order_id"] = (
    d["order_id"].astype(str).str.replace(
        r"-R$", "", regex=True
    )
)

r = refunded.copy()

r["base_order_id"] = (
    r["order_id"].astype(str).str.replace(
        r"-R$", "", regex=True
    )
)

refund_link = r.merge(
    d[["base_order_id", "city", "is_night"]],
    on="base_order_id",
    how="inner",
    suffixes=("_refund", "_original")
)

print("\nRefund rows matched to since-launch delivered orders:")
print(len(refund_link))

# --------------------------------------------------
# QUESTION 2: NET GMV BY CITY
# --------------------------------------------------

city_sales = d.groupby("city")["gmv"].sum()

city_refunds = refund_link.groupby("city_original")["gmv"].sum()

city_net = (
    city_sales.add(city_refunds, fill_value=0)
    .sort_values(ascending=False)
)

print("\nQUESTION 2: NET GMV BY CITY")
print(city_net.round(2))

# --------------------------------------------------
# QUESTION 6: CONTRIBUTION MARGIN NIGHT VS DAY
# --------------------------------------------------

gross_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]
night_store_cost = costs[
    "night_store_cost_per_store_per_night_inr"
]

rider_cost_map = dict(
    zip(
        rider_costs["hour"],
        rider_costs["rider_cost_per_order"]
    )
)

d["rider_cost"] = d["order_hour"].map(rider_cost_map)

d["net_revenue"] = (
    gross_margin * (d["gmv"] - d["discount"])
    + d["delivery_fee"]
)

d["order_contribution"] = (
    d["net_revenue"]
    - d["rider_cost"]
    - packaging_cost
)

# Calculate contribution before fixed night store costs
night_orders = d[d["is_night"]].copy()
day_orders = d[~d["is_night"]].copy()

# Include every night-enabled store and every calendar night
# from launch through the last delivered order date.
stores["night_enabled"] = (
    stores["night_enabled"].astype(str).str.lower() == "true"
)

night_enabled_stores = stores[
    stores["night_enabled"]
].copy()

last_date = pd.Timestamp(d["created_at_ist"].max()).normalize()

all_nights = pd.date_range(
    start=LAUNCH_DATE.date(),
    end=last_date.date(),
    freq="D"
)

store_nights = pd.MultiIndex.from_product(
    [
        night_enabled_stores["store_id"],
        all_nights.date
    ],
    names=["store_id", "order_date"]
).to_frame(index=False)

night_order_counts = (
    night_orders.groupby(
        ["store_id", "order_date"]
    ).size().reset_index(name="order_count")
)

store_nights = store_nights.merge(
    night_order_counts,
    on=["store_id", "order_date"],
    how="left"
)

store_nights["order_count"] = (
    store_nights["order_count"].fillna(0)
)

total_night_store_cost = (
    len(store_nights) * night_store_cost
)

night_contribution_before_store_cost = (
    night_orders["order_contribution"].sum()
)

night_total_contribution = (
    night_contribution_before_store_cost
    - total_night_store_cost
)

night_margin_per_order = (
    night_total_contribution / len(night_orders)
)

day_margin_per_order = (
    day_orders["order_contribution"].sum()
    / len(day_orders)
)

print("\nQUESTION 6: CONTRIBUTION MARGIN")
print(f"Night contribution/order: ₹{night_margin_per_order:.2f}")
print(f"Day contribution/order: ₹{day_margin_per_order:.2f}")
print(f"Total night store cost: ₹{total_night_store_cost:.2f}")

# --------------------------------------------------
# QUESTION 7: CITY WITH MOST NEGATIVE NIGHT MARGIN
# --------------------------------------------------

night_orders["contribution_after_store_cost"] = (
    night_orders["order_contribution"]
)

city_store_costs = (
    night_enabled_stores.groupby("city").size()
    * len(all_nights)
    * night_store_cost
)

city_night_contribution = (
    night_orders.groupby("city")[
        "contribution_after_store_cost"
    ].sum()
)

city_night_orders = night_orders.groupby("city").size()

city_margin = (
    city_night_contribution
    .sub(city_store_costs, fill_value=0)
    .div(city_night_orders)
    .sort_values()
)

print("\nQUESTION 7: NIGHT CONTRIBUTION MARGIN BY CITY")
print(city_margin.round(2))

print(
    "Most negative city:",
    city_margin.index[0]
)

# --------------------------------------------------
# QUESTION 8: NIGHT REPEAT RATE
# --------------------------------------------------

night_customer_orders = (
    night_orders.groupby("customer_id").size()
)

customers_with_night_orders = len(night_customer_orders)

repeat_night_customers = (
    night_customer_orders >= 2
).sum()

night_repeat_rate = (
    repeat_night_customers
    / customers_with_night_orders
    * 100
)

print("\nQUESTION 8: NIGHT REPEAT RATE")
print("Customers with night orders:", customers_with_night_orders)
print("Customers with 2+ night orders:", repeat_night_customers)
print(f"Night repeat rate: {night_repeat_rate:.2f}%")

# --------------------------------------------------
# QUESTION 9: REFUND RATE NIGHT VS DAY
# --------------------------------------------------

print("\nQUESTION 9: REFUND RATE NIGHT VS DAY")

for band, label in [(True, "Night"), (False, "Day")]:

    band_gmv = d.loc[
        d["is_night"] == band, "gmv"
    ].sum()

    band_refunds = -refund_link.loc[
        refund_link["is_night_original"] == band,
        "gmv"
    ].sum()

    refund_rate = band_refunds / band_gmv * 100

    print(
        f"{label} refunded GMV: ₹{band_refunds:.2f} | "
        f"GMV: ₹{band_gmv:.2f} | "
        f"Refund rate: {refund_rate:.2f}%"
    )

# --------------------------------------------------
# QUESTION 12: EXPERIMENT RESULTS
# --------------------------------------------------

night_orders_per_customer = (
    night_orders.groupby("customer_id").size()
)

experiment_results = experiment.groupby(
    "experiment_group"
)["customer_id"].nunique().to_frame(
    "assigned_users"
)

experiment_results["night_orders"] = (
    experiment.groupby("experiment_group")["customer_id"]
    .apply(
        lambda ids: night_orders_per_customer.reindex(
            ids
        ).fillna(0).sum()
    )
)

experiment_results["night_orders_per_user"] = (
    experiment_results["night_orders"]
    / experiment_results["assigned_users"]
)

print("\nQUESTION 12: EXPERIMENT RESULTS")
print(experiment_results.round(6))

control_rate = experiment_results.loc[
    "control", "night_orders_per_user"
]

free_delivery_rate = experiment_results.loc[
    "free_delivery", "night_orders_per_user"
]

lift = (
    (free_delivery_rate - control_rate)
    / control_rate
    * 100
)

print(f"\nFree delivery lift: {lift:.2f}%")

# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

results = {
    "question_2_net_gmv_by_city": city_net.round(2).to_dict(),
    "question_6_night_contribution_per_order": round(
        night_margin_per_order, 2
    ),
    "question_6_day_contribution_per_order": round(
        day_margin_per_order, 2
    ),
    "question_6_total_night_store_cost": round(
        total_night_store_cost, 2
    ),
    "question_7_city_night_margin": city_margin.round(2).to_dict(),
    "question_8_night_repeat_rate_percent": round(
        night_repeat_rate, 2
    ),
    "question_9_refund_rows_matched": len(refund_link),
    "question_12_experiment": experiment_results.round(6).to_dict(),
    "question_12_free_delivery_lift_percent": round(lift, 2)
}

output_file = PROCESSED_DIR / "remaining_business_answers.json"

with open(output_file, "w") as file:
    json.dump(results, file, indent=4)

print("\nAll remaining answers saved successfully.")
print(output_file)
