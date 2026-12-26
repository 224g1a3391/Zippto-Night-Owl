
from pathlib import Path
import json

import pandas as pd
import streamlit as st
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Zippto Night Owl | Analytics",
    page_icon="🌙",
    layout="wide"
)

# --------------------------------------------------
# FILE PATHS
# app.py is inside notebooks, so go up one folder
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"

LAUNCH_DATE = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

# --------------------------------------------------
# DASHBOARD DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)

st.title("🌙 Zippto Night Owl")
st.subheader("Food Delivery Business Analytics Dashboard")
st.caption(
    "Analysis of delivery operations, night performance, "
    "customer behaviour and business profitability."
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data():
    delivered = pd.read_csv(
        PROCESSED_DIR / "orders_delivered_clean.csv"
    )

    refunded = pd.read_csv(
        PROCESSED_DIR / "orders_refunded_clean.csv"
    )

    with open(
        PROCESSED_DIR / "remaining_business_answers.json",
        "r"
    ) as file:
        results = json.load(file)

    for df in [delivered, refunded]:
        df["created_at_ist"] = pd.to_datetime(
            df["created_at_ist"],
            errors="coerce",
            utc=True
        ).dt.tz_convert("Asia/Kolkata")

        df["order_hour"] = df["created_at_ist"].dt.hour
        df["is_night"] = df["order_hour"].isin([0, 1, 2, 3])

    return delivered, refunded, results


try:
    delivered, refunded, results = load_data()

except Exception as error:
    st.error("Unable to load project data.")
    st.exception(error)
    st.stop()

# --------------------------------------------------
# FILTER SINCE LAUNCH
# --------------------------------------------------

since_launch = delivered[
    delivered["created_at_ist"] >= LAUNCH_DATE
].copy()

night = since_launch[since_launch["is_night"]]
day = since_launch[~since_launch["is_night"]]

total_orders = len(delivered)
launch_orders = len(since_launch)

night_share = (
    len(night) / launch_orders * 100
    if launch_orders else 0
)

night_aov = night["gmv"].mean()
day_aov = day["gmv"].mean()

night_on_time = (
    (night["delivered_minutes"] <= night["promised_minutes"]).mean() * 100
)

day_on_time = (
    (day["delivered_minutes"] <= day["promised_minutes"]).mean() * 100
)

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Dashboard Menu")

section = st.sidebar.radio(
    "Select section",
    [
        "Overview",
        "City Performance",
        "Night vs Day Analysis",
        "Customer Behaviour",
        "Profitability",
        "Experiment Results",
        "All 12 Business Questions"
    ]
)

st.sidebar.divider()
st.sidebar.info(
    "Project: Zippto Night Owl\n\n"
    "Data period: 16 weeks\n\n"
    "Night definition: 00:00–03:59 IST\n\n"
    "Launch date: 28 September 2026"
)

# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if section == "Overview":

    st.header("Business Overview")

    st.write(
        "A summary of cleaned delivery orders and "
        "business performance since launch."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Delivered Orders", f"{total_orders:,}")
    c2.metric("Orders Since Launch", f"{launch_orders:,}")
    c3.metric("Night Order Share", f"{night_share:.2f}%")
    c4.metric("Cities", since_launch["city"].nunique())

    st.divider()

    st.subheader("Night vs Day Order Distribution")

    order_counts = pd.DataFrame({
        "Order Type": ["Night", "Day"],
        "Orders": [len(night), len(day)]
    })

    fig = px.pie(
        order_counts,
        names="Order Type",
        values="Orders",
        hole=0.55,
        title="Delivered Orders Since Launch"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Key Business Findings")

    col1, col2, col3 = st.columns(3)

    col1.warning(
        "Night delivery is loss-making at ₹-21.52 per order."
    )

    col2.info(
        "Hyderabad has the most negative night margin."
    )

    col3.success(
        "Free delivery experiment shows 14.85% lift."
    )

# --------------------------------------------------
# CITY PERFORMANCE
# --------------------------------------------------

elif section == "City Performance":

    st.header("City Performance")

    city_gmv = (
        results["question_2_net_gmv_by_city"]
    )

    city_df = pd.DataFrame(
        list(city_gmv.items()),
        columns=["City", "Net GMV"]
    ).sort_values("Net GMV", ascending=False)

    fig = px.bar(
        city_df,
        x="City",
        y="Net GMV",
        color="City",
        text_auto=".2s",
        title="Net GMV by City"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Net GMV Details")
    st.dataframe(
        city_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Net GMV = delivered GMV plus linked negative refund GMV."
    )

# --------------------------------------------------
# NIGHT VS DAY ANALYSIS
# --------------------------------------------------

elif section == "Night vs Day Analysis":

    st.header("Night vs Day Performance")

    comparison = pd.DataFrame({
        "Metric": [
            "Orders",
            "Average Order Value (₹)",
            "On-time Delivery (%)",
            "Refund Rate (%)"
        ],
        "Night": [
            len(night),
            night_aov,
            night_on_time,
            2.72
        ],
        "Day": [
            len(day),
            day_aov,
            day_on_time,
            1.81
        ]
    })

    st.dataframe(
        comparison.round(2),
        use_container_width=True,
        hide_index=True
    )

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            comparison.iloc[1:3].melt(
                id_vars="Metric",
                var_name="Order Type",
                value_name="Value"
            ),
            x="Metric",
            y="Value",
            color="Order Type",
            barmode="group",
            title="AOV and On-time Performance"
        )
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        fig = px.bar(
            pd.DataFrame({
                "Order Type": ["Night", "Day"],
                "Refund Rate": [2.72, 1.81]
            }),
            x="Order Type",
            y="Refund Rate",
            color="Order Type",
            title="Refund Rate Comparison"
        )
        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# CUSTOMER BEHAVIOUR
# --------------------------------------------------

elif section == "Customer Behaviour":

    st.header("Customer Behaviour")

    q8 = results["question_8_night_repeat_rate_percent"]

    c1, c2, c3 = st.columns(3)

    c1.metric("Night Customers", "8,968")
    c2.metric("Repeat Night Customers", "7,687")
    c3.metric("Night Repeat Rate", f"{q8:.2f}%")

    st.success(
        f"{q8:.2f}% of customers with night orders "
        "placed at least two night orders."
    )

# --------------------------------------------------
# PROFITABILITY
# --------------------------------------------------

elif section == "Profitability":

    st.header("Contribution Margin Analysis")

    night_margin = results[
        "question_6_night_contribution_per_order"
    ]

    day_margin = results[
        "question_6_day_contribution_per_order"
    ]

    store_cost = results[
        "question_6_total_night_store_cost"
    ]

    c1, c2, c3 = st.columns(3)

    c1.metric("Night Margin / Order", f"₹{night_margin:.2f}")
    c2.metric("Day Margin / Order", f"₹{day_margin:.2f}")
    c3.metric("Night Store Cost", f"₹{store_cost:,.0f}")

    margin_df = pd.DataFrame({
        "Order Type": ["Night", "Day"],
        "Contribution Margin": [night_margin, day_margin]
    })

    fig = px.bar(
        margin_df,
        x="Order Type",
        y="Contribution Margin",
        color="Order Type",
        title="Contribution Margin per Order"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Night Contribution Margin by City")

    city_margin = results["question_7_city_night_margin"]

    margin_city_df = pd.DataFrame(
        list(city_margin.items()),
        columns=["City", "Margin per Order"]
    ).sort_values("Margin per Order")

    fig = px.bar(
        margin_city_df,
        x="City",
        y="Margin per Order",
        color="Margin per Order",
        title="Night Contribution Margin by City"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        margin_city_df.round(2),
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# EXPERIMENT RESULTS
# --------------------------------------------------

elif section == "Experiment Results":

    st.header("Free Delivery Experiment")

    experiment = results["question_12_experiment"]

    experiment_df = pd.DataFrame({
        "Experiment Group": ["control", "free_delivery"],
        "Assigned Users": [
            experiment["assigned_users"]["control"],
            experiment["assigned_users"]["free_delivery"]
        ],
        "Night Orders": [
            experiment["night_orders"]["control"],
            experiment["night_orders"]["free_delivery"]
        ],
        "Night Orders per User": [
            experiment["night_orders_per_user"]["control"],
            experiment["night_orders_per_user"]["free_delivery"]
        ]
    })

    lift = results[
        "question_12_free_delivery_lift_percent"
    ]

    st.metric("Free Delivery Lift", f"{lift:.2f}%")

    fig = px.bar(
        experiment_df,
        x="Experiment Group",
        y="Night Orders per User",
        color="Experiment Group",
        text_auto=".3f",
        title="Night Orders per Assigned User"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        experiment_df.round(4),
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# ALL 12 BUSINESS QUESTIONS
# --------------------------------------------------

elif section == "All 12 Business Questions":

    st.header("All 12 Business Questions and Answers")

    answers = [
        ("Q1. Total delivered orders after cleaning",
         "316,981 delivered orders"),

        ("Q2. Net GMV by city",
         "See City Performance section"),

        ("Q3. Night share of orders since launch",
         "16.89%"),

        ("Q4. Night vs day average order value",
         "Night ₹475.08 | Day ₹575.30"),

        ("Q5. Night vs day on-time delivery",
         "Night 80.31% | Day 66.58%"),

        ("Q6. Night vs day contribution margin",
         f"Night ₹{night_margin if 'night_margin' in globals() else results['question_6_night_contribution_per_order']:.2f} | "
         f"Day ₹{results['question_6_day_contribution_per_order']:.2f}"),

        ("Q7. City with most negative night margin",
         "Hyderabad: ₹-52.14 per order"),

        ("Q8. Night repeat customer rate",
         "85.72%"),

        ("Q9. Night vs day refund rate",
         "Night 2.72% | Day 1.81%"),

        ("Q10. Duplicate order rows removed",
         "3,702 rows"),

        ("Q11. Raw UTC timestamp rows",
         "102,224 rows"),

        ("Q12. Free delivery experiment lift",
         "14.85%")
    ]

    for question, answer in answers:
        with st.expander(question):
            st.write(answer)

    st.divider()

    st.subheader("Business Recommendations")

    st.markdown("""
    1. Review night delivery costs to reduce losses per order.
    2. Investigate Hyderabad's negative night contribution margin.
    3. Study the high night repeat rate to improve customer retention.
    4. Evaluate the free delivery experiment further, including its effect on profitability.
    5. Monitor refund rates and delivery performance separately for night and day.
    """)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Zippto Night Owl | Data Analytics Project | "
    "Python • Pandas • Streamlit • Plotly"
)
