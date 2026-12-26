
from pathlib import Path
import pandas as pd

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# Load experiment assignment data
assignment = pd.read_csv(
    RAW_DIR / "experiment_assignment.csv"
)

# Load customer data
customers = pd.read_csv(
    RAW_DIR / "customers.csv"
)

# Load cleaned delivered orders
orders = pd.read_csv(
    PROCESSED_DIR / "orders_delivered_clean.csv"
)

print("\n========== EXPERIMENT ASSIGNMENT ==========")
print("Shape:", assignment.shape)
print("Columns:", assignment.columns.tolist())
print("\nFirst 5 rows:")
print(assignment.head())

print("\nExperiment group counts:")
print(assignment.iloc[:, 1].value_counts(dropna=False))

print("\n========== CUSTOMER DATA ==========")
print("Shape:", customers.shape)
print("Columns:", customers.columns.tolist())
print("\nFirst 5 rows:")
print(customers.head())

print("\n========== CLEANED DELIVERED ORDERS ==========")
print("Shape:", orders.shape)
print("Columns:", orders.columns.tolist())
print("\nFirst 5 rows:")
print(orders.head())

print("\n========== DATA TYPES ==========")
print("\nAssignment:")
print(assignment.dtypes)

print("\nOrders:")
print(orders.dtypes)
