
import pandas as pd
import os

# Find project folder
project_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

processed_folder = os.path.join(
    project_folder, "data", "processed"
)

# Read analyzed orders
file_path = os.path.join(
    processed_folder,
    "orders_with_night_flags.csv"
)

orders = pd.read_csv(file_path)

print("Total orders:", len(orders))

# 1. Check order status
print("\nOrder status counts:")
print(orders["status"].value_counts(dropna=False))

# 2. Check test orders
print("\nTest order counts:")
print(orders["is_test"].value_counts(dropna=False))

# 3. Check status and test orders together
print("\nStatus and test order summary:")
print(
    pd.crosstab(
        orders["status"],
        orders["is_test"],
        margins=True
    )
)

# 4. Check delivered orders
delivered = orders[orders["status"] == "DELIVERED"]

print("\nDelivered order count:", len(delivered))

# 5. Check delivered test and non-test orders
print("\nDelivered test/non-test breakdown:")
print(delivered["is_test"].value_counts())

# 6. Check missing delivery time by status
print("\nMissing delivered minutes by status:")
print(
    orders.groupby("status")["delivered_minutes"]
    .apply(lambda x: x.isna().sum())
)

# 7. Check refunded order examples
refunded = orders[orders["status"] == "REFUNDED"]

print("\nRefunded order count:", len(refunded))

print("\nFirst 5 refunded orders:")
print(
    refunded[
        ["order_id", "status", "gmv", "discount", "is_test"]
    ].head()
)

print("\nStatus and test-order analysis completed!")
