
from pathlib import Path
import pandas as pd

# -----------------------------------------
# 1. PROJECT FILE PATHS
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = BASE_DIR / "data" / "raw" / "orders.csv"
DELIVERED_FILE = BASE_DIR / "data" / "processed" / "orders_delivered_clean.csv"
REFUNDED_FILE = BASE_DIR / "data" / "processed" / "orders_refunded_clean.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("ZIP PTO NIGHT OWL - DATA QUALITY REPORT")
print("=" * 60)

# -----------------------------------------
# 2. LOAD DATA
# -----------------------------------------

raw = pd.read_csv(RAW_FILE)
delivered = pd.read_csv(DELIVERED_FILE)
refunded = pd.read_csv(REFUNDED_FILE)

print("\n1. DATASET ROW COUNTS")
print("-" * 40)

print("Original raw rows:", len(raw))
print("Clean delivered rows:", len(delivered))
print("Clean refunded rows:", len(refunded))

# -----------------------------------------
# 3. DUPLICATE CHECK
# -----------------------------------------

exact_duplicates = raw.duplicated().sum()

duplicate_order_rows = raw.duplicated(
    subset=["order_id"]
).sum()

unique_order_ids = raw["order_id"].nunique()

deduplicated = raw.drop_duplicates(
    subset=["order_id"],
    keep="first"
)

print("\n2. DUPLICATE CHECK")
print("-" * 40)

print("Exact duplicate rows:", exact_duplicates)
print("Repeated order ID rows:", duplicate_order_rows)
print("Unique order IDs:", unique_order_ids)
print("Rows after order ID deduplication:", len(deduplicated))

# -----------------------------------------
# 4. CITY NAME CLEANING
# -----------------------------------------

city_aliases = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

raw_city = raw["city"].astype(str).str.strip().str.lower()

city_variants = (
    raw_city.value_counts()
    .rename_axis("original_city_name")
    .reset_index(name="rows")
)

city_variants["clean_city_name"] = (
    city_variants["original_city_name"]
    .map(city_aliases)
)

city_variants = city_variants[
    city_variants["original_city_name"]
    != city_variants["clean_city_name"]
]

print("\n3. CITY NAME CLEANING")
print("-" * 40)

print("Original city spellings found:")
print(city_variants.to_string(index=False))

print("\nCleaned city counts:")
print(delivered["city"].value_counts().to_string())

# -----------------------------------------
# 5. TIMESTAMP TIMEZONE CHECK
# -----------------------------------------

source_counts = raw["source_system"].value_counts()

legacy_rows = raw[
    raw["source_system"] == "legacy_pos"
].copy()

app_rows = raw[
    raw["source_system"] == "app"
].copy()

print("\n4. TIMESTAMP TIMEZONE CHECK")
print("-" * 40)

print("Raw app rows (IST):", len(app_rows))
print("Raw legacy POS rows (UTC):", len(legacy_rows))

# Check how many legacy timestamps change
# their night/day classification after UTC to IST conversion.

legacy_utc = pd.to_datetime(
    legacy_rows["created_at"],
    utc=True,
    errors="coerce"
)

legacy_ist = legacy_utc.dt.tz_convert("Asia/Kolkata")

raw_utc_night = legacy_utc.dt.hour < 4
converted_ist_night = legacy_ist.dt.hour < 4

changed_night_classification = (
    raw_utc_night != converted_ist_night
).sum()

print(
    "Legacy timestamps whose night/day classification changes "
    "after UTC-to-IST conversion:",
    changed_night_classification
)

# -----------------------------------------
# 6. TEST ORDER CHECK
# -----------------------------------------

test_counts = deduplicated["is_test"].value_counts()

test_orders = (
    deduplicated["is_test"].astype(str).str.lower()
    .isin(["true", "1", "yes"]).sum()
)

print("\n5. TEST ORDER CHECK")
print("-" * 40)

print("Test orders after deduplication:", test_orders)
print("Non-test orders after deduplication:", len(deduplicated) - test_orders)

# -----------------------------------------
# 7. STATUS CHECK
# -----------------------------------------

print("\n6. ORDER STATUS CHECK")
print("-" * 40)

print("Raw status counts:")
print(raw["status"].value_counts().to_string())

print("\nStatus counts after deduplication:")
print(deduplicated["status"].value_counts().to_string())

print("\nClean delivered rows:", len(delivered))
print("Clean refunded rows:", len(refunded))

# -----------------------------------------
# 8. MISSING VALUES
# -----------------------------------------

print("\n7. MISSING VALUE CHECK")
print("-" * 40)

missing_values = raw.isnull().sum()

print(
    missing_values[missing_values > 0].to_string()
)

# -----------------------------------------
# 9. NIGHT / DAY CLASSIFICATION
# -----------------------------------------

print("\n8. NIGHT AND DAY CLASSIFICATION")
print("-" * 40)

delivered["created_at_ist"] = pd.to_datetime(
    delivered["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

since_launch = delivered[
    delivered["created_at_ist"] >= launch_date
].copy()

since_launch["order_hour"] = (
    since_launch["created_at_ist"].dt.hour
)

since_launch["time_band"] = since_launch[
    "order_hour"
].apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

print("Delivered orders since launch:", len(since_launch))
print("\nNight/day counts:")
print(since_launch["time_band"].value_counts().to_string())

print(
    "\nNight orders:",
    (since_launch["time_band"] == "Night").sum()
)

print(
    "Day orders:",
    (since_launch["time_band"] == "Day").sum()
)

# -----------------------------------------
# 10. CREATE SUMMARY REPORT
# -----------------------------------------

report_rows = [
    ["Original raw rows", len(raw), "Starting dataset"],
    ["Exact duplicate rows", exact_duplicates, "Exact repeated rows identified"],
    ["Repeated order ID rows", duplicate_order_rows, "Removed during order ID deduplication"],
    ["Unique order IDs", unique_order_ids, "One unique ID per order"],
    ["Rows after deduplication", len(deduplicated), "After removing repeated order IDs"],
    ["Raw legacy UTC rows", len(legacy_rows), "Converted to IST"],
    ["Test orders after deduplication", test_orders, "Excluded from main delivered analysis"],
    ["Clean delivered rows", len(delivered), "Main delivered dataset"],
    ["Clean refunded rows", len(refunded), "Kept separately from delivered orders"],
    ["Delivered orders since launch", len(since_launch), "From 28 September 2026"],
    ["Night orders since launch", (since_launch["time_band"] == "Night").sum(), "00:00 to before 04:00 IST"],
    ["Day orders since launch", (since_launch["time_band"] == "Day").sum(), "04:00 to before 00:00 IST"],
    ["Legacy rows with changed night/day classification", changed_night_classification, "After UTC to IST conversion"]
]

summary = pd.DataFrame(
    report_rows,
    columns=["Check", "Rows", "Explanation"]
)

summary_file = OUTPUT_DIR / "data_quality_summary.csv"
summary.to_csv(summary_file, index=False)

# -----------------------------------------
# 11. SAVE CITY VARIANTS
# -----------------------------------------

city_file = OUTPUT_DIR / "city_name_variants.csv"
city_variants.to_csv(city_file, index=False)

# -----------------------------------------
# 12. FINAL OUTPUT
# -----------------------------------------

print("\n" + "=" * 60)
print("FINAL DATA QUALITY SUMMARY")
print("=" * 60)

print(summary.to_string(index=False))

print("\nFiles saved successfully:")
print(summary_file)
print(city_file)


# -----------------------------------------
# 13. ADDITIONAL TEST ORDER CHECK
# -----------------------------------------

print("\nTEST ORDERS BY STATUS")
print("-" * 40)

test_mask = (
    deduplicated["is_test"].astype(str).str.lower()
    .isin(["true", "1", "yes"])
)

print(
    deduplicated.loc[test_mask, "status"]
    .value_counts()
    .to_string()
)

# -----------------------------------------
# 14. REFUND VALIDATION
# -----------------------------------------

print("\nREFUND VALIDATION")
print("-" * 40)

negative_refunds = (refunded["gmv"] < 0).sum()
zero_refunds = (refunded["gmv"] == 0).sum()
positive_refunds = (refunded["gmv"] > 0).sum()

print("Total refund rows:", len(refunded))
print("Negative GMV refund rows:", negative_refunds)
print("Zero GMV refund rows:", zero_refunds)
print("Positive GMV refund rows:", positive_refunds)


print("\nDATA QUALITY REPORT COMPLETED!")
