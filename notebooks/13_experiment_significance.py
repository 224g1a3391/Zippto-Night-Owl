
from pathlib import Path
import numpy as np
import pandas as pd
from statistics import NormalDist

# --------------------------------------------------
# 1. Load user-level experiment data
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"

data = pd.read_csv(
    PROCESSED_DIR / "experiment_user_level.csv"
)

control = data[data["experiment_group"] == "control"].copy()
free = data[data["experiment_group"] == "free_delivery"].copy()

rng = np.random.default_rng(42)
BOOTSTRAPS = 3000
normal = NormalDist()

# --------------------------------------------------
# 2. Helper functions
# --------------------------------------------------

def welch_test(a, b):
    """Welch's two-sample test with large-sample normal p-value."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    difference = b.mean() - a.mean()

    se = np.sqrt(
        a.var(ddof=1) / len(a) +
        b.var(ddof=1) / len(b)
    )

    z = difference / se if se > 0 else 0
    p_value = 2 * (1 - normal.cdf(abs(z)))

    return difference, z, p_value


def bootstrap_ci(values_control, values_free, metric):
    """Bootstrap difference: free delivery minus control."""
    results = []

    a = np.asarray(values_control, dtype=float)
    b = np.asarray(values_free, dtype=float)

    for _ in range(BOOTSTRAPS):
        sample_a = rng.choice(a, size=len(a), replace=True)
        sample_b = rng.choice(b, size=len(b), replace=True)

        results.append(sample_b.mean() - sample_a.mean())

    low, high = np.percentile(results, [2.5, 97.5])

    print(f"{metric} difference: {b.mean() - a.mean():.4f}")
    print(f"{metric} 95% bootstrap CI: ({low:.4f}, {high:.4f})")

    return low, high


def ratio_bootstrap_ci(control_data, free_data):
    """Bootstrap AOV using customer-level GMV and order totals."""
    results = []

    for _ in range(BOOTSTRAPS):
        a = control_data.iloc[
            rng.integers(0, len(control_data), len(control_data))
        ]
        b = free_data.iloc[
            rng.integers(0, len(free_data), len(free_data))
        ]

        aov_a = a["total_gmv"].sum() / a["night_orders"].sum()
        aov_b = b["total_gmv"].sum() / b["night_orders"].sum()

        results.append(aov_b - aov_a)

    low, high = np.percentile(results, [2.5, 97.5])

    aov_a = (
        control_data["total_gmv"].sum() /
        control_data["night_orders"].sum()
    )
    aov_b = (
        free_data["total_gmv"].sum() /
        free_data["night_orders"].sum()
    )

    print(f"AOV difference: ₹{aov_b - aov_a:.2f}")
    print(f"AOV 95% bootstrap CI: ₹{low:.2f} to ₹{high:.2f}")


# --------------------------------------------------
# 3. Conversion significance
# --------------------------------------------------

print("\n========== CONVERSION SIGNIFICANCE ==========")

conv_a = control["converted"].astype(int).to_numpy()
conv_b = free["converted"].astype(int).to_numpy()

p_a = conv_a.mean()
p_b = conv_b.mean()

pooled = (
    conv_a.sum() + conv_b.sum()
) / (
    len(conv_a) + len(conv_b)
)

se = np.sqrt(
    pooled * (1 - pooled) *
    (1 / len(conv_a) + 1 / len(conv_b))
)

z = (p_b - p_a) / se
p_value = 2 * (1 - normal.cdf(abs(z)))

print(f"Control conversion: {p_a * 100:.2f}%")
print(f"Free delivery conversion: {p_b * 100:.2f}%")
print(f"Difference: {(p_b - p_a) * 100:.2f} percentage points")
print(f"Z statistic: {z:.4f}")
print(f"Two-sided p-value (normal approximation): {p_value:.6f}")

bootstrap_ci(
    conv_a,
    conv_b,
    "Conversion rate (proportion)"
)

# --------------------------------------------------
# 4. Night order frequency significance
# --------------------------------------------------

print("\n========== ORDER FREQUENCY SIGNIFICANCE ==========")

freq_a = control["night_orders"].to_numpy()
freq_b = free["night_orders"].to_numpy()

difference, z, p_value = welch_test(freq_a, freq_b)

print(f"Control orders per assigned user: {freq_a.mean():.4f}")
print(f"Free delivery orders per assigned user: {freq_b.mean():.4f}")
print(f"Difference: {difference:.4f}")
print(f"Welch test statistic: {z:.4f}")
print(f"Two-sided p-value (normal approximation): {p_value:.6f}")

bootstrap_ci(
    freq_a,
    freq_b,
    "Orders per assigned user"
)

# --------------------------------------------------
# 5. AOV confidence interval
# --------------------------------------------------

print("\n========== AOV CONFIDENCE INTERVAL ==========")

ratio_bootstrap_ci(control, free)

# Compare customer-level average AOV among customers
# who placed at least one delivered night order.
aov_a = control.loc[
    control["night_orders"] > 0, "average_order_value"
].dropna().to_numpy()

aov_b = free.loc[
    free["night_orders"] > 0, "average_order_value"
].dropna().to_numpy()

difference, z, p_value = welch_test(aov_a, aov_b)

print("\nCustomer-level average AOV comparison:")
print(f"Control: ₹{aov_a.mean():.2f}")
print(f"Free delivery: ₹{aov_b.mean():.2f}")
print(f"Difference: ₹{difference:.2f}")
print(f"Welch test statistic: {z:.4f}")
print(f"Two-sided p-value (normal approximation): {p_value:.6f}")

print("\n========== INTERPRETATION GUIDE ==========")
print("p-value below 0.05: statistically significant at 5% level.")
print("95% CI excluding zero: evidence of a difference.")
print("These tests do not by themselves prove business profitability.")

print("\nExperiment significance analysis completed.")
