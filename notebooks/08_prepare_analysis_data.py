
import pandas as pd
import os

# Find project folder
project_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

processed_folder = os.path.join(
    project_folder, "data", "processed"
)

# Read the combined cleaned dataset
file_path = os.path.join(
    processed_folder, "orders_with_night_flags.csv"
)

orders = pd.read_csv(file_path)

# Prepare delivered, non-test orders
delivered_orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["is_test"] == False)
].copy()

# Prepare refunded orders separately
refunded_orders = orders[
    (orders["status"] == "REFUNDED") &
    (orders["is_test"] == False)
].copy()

# Save both datasets
delivered_path = os.path.join(
    processed_folder, "orders_delivered_clean.csv"
)

refunded_path = os.path.join(
    processed_folder, "orders_refunded_clean.csv"
)

delivered_orders.to_csv(delivered_path, index=False)
refunded_orders.to_csv(refunded_path, index=False)

# Display results
print("Original total orders:", len(orders))

print("\nDelivered non-test orders:", len(delivered_orders))
print("Refunded non-test orders:", len(refunded_orders))

print("\nDelivered orders by city:")
print(delivered_orders["city"].value_counts())

print("\nDelivered orders by night/day:")
print(delivered_orders["is_night"].value_counts())

print("\nRows saved:")
print("Delivered dataset:", len(delivered_orders))
print("Refunded dataset:", len(refunded_orders))

print("\nBoth analysis datasets saved successfully!")
