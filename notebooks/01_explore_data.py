import pandas as pd
import os

# Get project folder
project_folder = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Dataset location
data_folder = os.path.join(project_folder, "data", "raw")

# Read orders CSV file
orders = pd.read_csv(os.path.join(data_folder, "orders.csv"))

# Display first 5 rows
print("\nFirst 5 rows of Orders:")
print(orders.head())

# Display number of rows and columns
print("\nDataset Shape:")
print(orders.shape)

# Display column names
print("\nColumn Names:")
print(orders.columns.tolist())

# Check data types
print("\nData Types:")
print(orders.dtypes)

# Check missing values
print("\nMissing Values:")
print(orders.isnull().sum())

# Check duplicate rows
print("\nDuplicate Rows:")
print(orders.duplicated().sum())

# 1. Check order status
print("\nORDER STATUS:")
print(orders["status"].value_counts(dropna=False))

# 2. Check duplicate order IDs
print("\nDUPLICATE ORDER IDs:")
print(orders["order_id"].duplicated().sum())

# 3. Check city names
print("\nCITY NAMES:")
print(orders["city"].value_counts())

# 4. Check date and time format
print("\nSAMPLE DATE VALUES:")
print(orders["created_at"].head(10))

# 5. Check source systems
print("\nSOURCE SYSTEMS:")
print(orders["source_system"].value_counts())

# 1. Investigate duplicate order IDs
print("\nDUPLICATE ORDER ID EXAMPLES:")

duplicate_orders = orders[
    orders["order_id"].duplicated(keep=False)
]

print(duplicate_orders.sort_values("order_id").head(10).to_string(index=False))


# 2. Check duplicate IDs by status
print("\nDUPLICATE ORDER IDS BY STATUS:")

print(
    duplicate_orders.groupby("status")["order_id"].count()
)


# 3. Check timestamp formats
print("\nTIMESTAMP FORMAT COUNTS:")

has_timezone = orders["created_at"].str.contains(
    r"(Z|[+-]\d{2}:\d{2})$",
    regex=True,
    na=False
)

print("With timezone:", has_timezone.sum())
print("Without timezone:", (~has_timezone).sum())


# 4. Check timestamp formats by source system
print("\nTIMESTAMP FORMAT BY SOURCE SYSTEM:")

print(
    orders.assign(has_timezone=has_timezone)
    .groupby("source_system")["has_timezone"]
    .value_counts()
)

# Count how many times each order ID appears
order_counts = orders["order_id"].value_counts()

# Find repeated order IDs
repeated_ids = order_counts[order_counts > 1]

print("\nDUPLICATE INVESTIGATION:")
print("Number of repeated order IDs:", len(repeated_ids))

print("\nHow many order IDs appear 2, 3, or more times?")
print(repeated_ids.value_counts().sort_index())

print("\nMaximum occurrences of one order ID:")
print(order_counts.max())

# Check source systems for repeated orders
duplicate_records = orders[
    orders["order_id"].isin(repeated_ids.index)
]

print("\nSOURCE SYSTEMS IN DUPLICATE RECORDS:")
print(duplicate_records.groupby("source_system").size())

# Check source-system combinations for duplicate orders

duplicate_records = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

source_pairs = (
    duplicate_records
    .groupby("order_id")["source_system"]
    .apply(lambda x: " + ".join(sorted(x)))
)

print("\nDUPLICATE SOURCE COMBINATIONS:")
print(source_pairs.value_counts())

print("\nTOTAL DUPLICATE ORDER IDs:")
print(len(source_pairs))


# STEP: Check whether repeated order IDs have matching details

core_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes",
    "is_test"
]

duplicate_records = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

# Find columns that have different values within each repeated order ID
differences = (
    duplicate_records
    .groupby("order_id")[core_columns]
    .nunique(dropna=False)
)

# An order ID is considered different if any core column has
# more than one distinct value
mismatch_ids = differences.index[
    differences.gt(1).any(axis=1)
]

print("\nDUPLICATE ORDER DETAIL CHECK:")
print("Total repeated order IDs:", len(differences))
print("Order IDs with matching core details:",
      len(differences) - len(mismatch_ids))
print("Order IDs with different core details:", len(mismatch_ids))

print("\nSAMPLE ORDER IDs WITH DIFFERENT DETAILS:")

if len(mismatch_ids) > 0:
    print(
        duplicate_records[
            duplicate_records["order_id"].isin(mismatch_ids)
        ].head(10).to_string(index=False)
    )
else:
    print("No differences found in the checked columns.")


# Check city and timestamp differences in repeated order IDs

extra_columns = ["city", "created_at"]

extra_check = (
    duplicate_records
    .groupby("order_id")[extra_columns]
    .nunique(dropna=False)
)

print("\nCITY AND TIMESTAMP CHECK:")
print(
    "Order IDs with different city values:",
    (extra_check["city"] > 1).sum()
)
print(
    "Order IDs with different timestamp values:",
    (extra_check["created_at"] > 1).sum()
)

print("\nSAMPLE CITY AND TIMESTAMP DIFFERENCES:")

different_ids = extra_check.index[
    (extra_check["city"] > 1) |
    (extra_check["created_at"] > 1)
]

if len(different_ids) > 0:
    print(
        duplicate_records[
            duplicate_records["order_id"].isin(different_ids)
        ][["order_id", "city", "created_at", "source_system"]]
        .head(10)
        .to_string(index=False)
    )
else:
    print("No differences found.")


# STEP: Normalize timestamps and compare duplicate orders

duplicate_records = duplicate_records.copy()

# Convert app timestamps from IST to UTC
app_mask = duplicate_records["source_system"] == "app"

duplicate_records.loc[app_mask, "timestamp_utc"] = (
    pd.to_datetime(
        duplicate_records.loc[app_mask, "created_at"],
        errors="coerce"
    )
    .dt.tz_localize("Asia/Kolkata")
    .dt.tz_convert("UTC")
)

# Convert legacy_pos timestamps directly to UTC
legacy_mask = duplicate_records["source_system"] == "legacy_pos"

duplicate_records.loc[legacy_mask, "timestamp_utc"] = (
    pd.to_datetime(
        duplicate_records.loc[legacy_mask, "created_at"],
        utc=True,
        errors="coerce"
    )
)

# Compare normalized timestamps for each repeated order ID
time_check = (
    duplicate_records
    .groupby("order_id")["timestamp_utc"]
    .nunique(dropna=False)
)

print("\nNORMALIZED TIMESTAMP CHECK:")
print("Total repeated order IDs:", len(time_check))
print("Orders with matching timestamps:",
      (time_check == 1).sum())
print("Orders with different timestamps:",
      (time_check > 1).sum())

# Show examples only if timestamps still differ
time_mismatch_ids = time_check.index[time_check > 1]

if len(time_mismatch_ids) > 0:
    print("\nSAMPLE TIMESTAMP MISMATCHES:")
    print(
        duplicate_records[
            duplicate_records["order_id"].isin(time_mismatch_ids)
        ][
            ["order_id", "created_at", "source_system", "timestamp_utc"]
        ].head(10).to_string(index=False)
    )
