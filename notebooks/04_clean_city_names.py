
import pandas as pd
import os

project_folder = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

processed_folder = os.path.join(
    project_folder, "data", "processed"
)

file_path = os.path.join(
    processed_folder, "orders_deduplicated.csv"
)

orders = pd.read_csv(file_path)

print("Rows before cleaning:", len(orders))

# Remove extra spaces and standardize letter case
orders["city_key"] = (
    orders["city"].astype(str).str.strip().str.casefold()
)

# Map all city variations to official city names
city_mapping = {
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

orders["city"] = orders["city_key"].map(city_mapping)

# Check for unmapped values
print("Missing city values:", orders["city"].isna().sum())

print("\nCleaned city counts:")
print(orders["city"].value_counts())

# Remove temporary column
orders.drop(columns=["city_key"], inplace=True)

# Save cleaned data
output_path = os.path.join(
    processed_folder, "orders_city_cleaned.csv"
)

orders.to_csv(output_path, index=False)

print("\nRows after cleaning:", len(orders))
print("Unique cities:", orders["city"].nunique())
print("Cleaned file saved successfully!")
