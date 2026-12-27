
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(
    page_title="Zippto Night Owl | Public Dashboard",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl")
st.subheader("Night-time Grocery Delivery Analytics")
st.caption(
    "Business performance analysis | Four cities | "
    "Launch date: 28 September 2026"
)

# --------------------------------------------------
# AGGREGATED RESULTS ONLY
# No customer IDs, order IDs or transaction records
# --------------------------------------------------

TOTAL_DELIVERED = 316981
LAUNCH_ORDERS = 173726
NIGHT_ORDERS = 29343
DAY_ORDERS = 144383

NIGHT_SHARE = 16.89
NIGHT_AOV = 475.08
DAY_AOV = 575.30
NIGHT_ON_TIME = 80.31
DAY_ON_TIME = 66.58
NIGHT_REFUND_RATE = 2.72
DAY_REFUND_RATE = 1.81

CITY_GMV = {
    "Bengaluru": 32123771.74,
    "Mumbai": 29164027.49,
    "Gurugram": 17017372.66,
    "Hyderabad": 16815852.52
}

CITY_MARGIN = {
    "Hyderabad": -52.14,
    "Gurugram": -50.65,
    "Mumbai": -9.41,
    "Bengaluru": -1.77
}

NIGHT_MARGIN = -21.52
DAY_MARGIN = 97.17
NIGHT_STORE_COST = 2060800.0
NIGHT_REPEAT_RATE = 85.72

EXPERIMENT = pd.DataFrame({
    "Experiment Group": ["Control", "Free Delivery"],
    "Assigned Users": [20902, 21098],
    "Night Orders": [13589, 15754],
    "Orders per User": [0.650129, 0.746706],
    "Contribution per User": [-5.36, -24.62]
})

LIFT = 14.85

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Dashboard Menu")

section = st.sidebar.radio(
    "Choose a section",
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
    "Cities: Bengaluru, Mumbai, Gurugram, Hyderabad\n\n"
    "Night hours: 00:00–03:59 IST\n\n"
    "Launch date: 28 September 2026"
)

# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if section == "Overview":

    st.header("Business Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Delivered Orders", f"{TOTAL_DELIVERED:,}")
    c2.metric("Orders Since Launch", f"{LAUNCH_ORDERS:,}")
    c3.metric("Night Order Share", f"{NIGHT_SHARE:.2f}%")
    c4.metric("Cities", "4")

    st.divider()

    st.subheader("Night vs Day Order Distribution")

    order_df = pd.DataFrame({
        "Order Type": ["Night", "Day"],
        "Orders": [NIGHT_ORDERS, DAY_ORDERS]
    })

    fig = px.pie(
        order_df,
        names="Order Type",
        values="Orders",
        hole=0.5
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Key Business Findings")

    c1, c2, c3 = st.columns(3)

    c1.warning("Night operations lose ₹21.52 per order.")
    c2.warning("Hyderabad has the lowest night contribution margin.")
    c3.info("Free delivery increased night order frequency by 14.85%.")

# --------------------------------------------------
# CITY PERFORMANCE
# --------------------------------------------------

elif section == "City Performance":

    st.header("City Performance Since Launch")

    city_df = pd.DataFrame(
        list(CITY_GMV.items()),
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

    st.dataframe(
        city_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption("Net GMV includes delivered GMV and linked negative refund GMV.")

# --------------------------------------------------
# NIGHT VS DAY
# --------------------------------------------------

elif section == "Night vs Day Analysis":

    st.header("Night vs Day Performance")

    comparison = pd.DataFrame({
        "Metric": [
            "Delivered Orders",
            "Average Order Value (₹)",
            "On-time Delivery (%)",
            "Refund Rate (%)"
        ],
        "Night": [
            NIGHT_ORDERS,
            NIGHT_AOV,
            NIGHT_ON_TIME,
            NIGHT_REFUND_RATE
        ],
        "Day": [
            DAY_ORDERS,
            DAY_AOV,
            DAY_ON_TIME,
            DAY_REFUND_RATE
        ]
    })

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )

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
        title="AOV and On-time Delivery"
    )
    st.plotly_chart(fig, use_container_width=True)

    refund_df = pd.DataFrame({
        "Order Type": ["Night", "Day"],
        "Refund Rate": [NIGHT_REFUND_RATE, DAY_REFUND_RATE]
    })

    fig = px.bar(
        refund_df,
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

    c1, c2, c3 = st.columns(3)

    c1.metric("Night Customers", "8,968")
    c2.metric("Repeat Night Customers", "7,687")
    c3.metric("Night Repeat Rate", f"{NIGHT_REPEAT_RATE:.2f}%")

    st.success(
        f"{NIGHT_REPEAT_RATE:.2f}% of customers with at least "
        "one night order placed multiple night orders."
    )

# --------------------------------------------------
# PROFITABILITY
# --------------------------------------------------

elif section == "Profitability":

    st.header("Contribution Margin Analysis")

    c1, c2, c3 = st.columns(3)

    c1.metric("Night Margin / Order", f"₹{NIGHT_MARGIN:.2f}")
    c2.metric("Day Margin / Order", f"₹{DAY_MARGIN:.2f}")
    c3.metric("Night Store Cost", f"₹{NIGHT_STORE_COST:,.0f}")

    margin_df = pd.DataFrame({
        "Order Type": ["Night", "Day"],
        "Contribution Margin": [NIGHT_MARGIN, DAY_MARGIN]
    })

    fig = px.bar(
        margin_df,
        x="Order Type",
        y="Contribution Margin",
        color="Order Type",
        title="Contribution Margin per Order"
    )
    st.plotly_chart(fig, use_container_width=True)

    city_margin_df = pd.DataFrame(
        list(CITY_MARGIN.items()),
        columns=["City", "Night Margin per Order"]
    ).sort_values("Night Margin per Order")

    fig = px.bar(
        city_margin_df,
        x="City",
        y="Night Margin per Order",
        color="City",
        title="Night Contribution Margin by City"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(
        city_margin_df,
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# EXPERIMENT RESULTS
# --------------------------------------------------

elif section == "Experiment Results":

    st.header("Free Delivery Experiment")

    st.metric("Night Order Frequency Lift", f"{LIFT:.2f}%")

    fig = px.bar(
        EXPERIMENT,
        x="Experiment Group",
        y="Orders per User",
        color="Experiment Group",
        text_auto=".3f",
        title="Night Orders per Assigned User"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Experiment Group Comparison")

    st.dataframe(
        EXPERIMENT,
        use_container_width=True,
        hide_index=True
    )

    st.warning(
        "Free delivery increased order frequency, but reduced "
        "fully loaded contribution per assigned user. "
        "The experiment does not support a blanket free-delivery policy."
    )

    st.caption(
        "Frequency lift: +14.85%. Conversion difference was not "
        "statistically significant (p = 0.377)."
    )

# --------------------------------------------------
# ALL 12 BUSINESS QUESTIONS
# --------------------------------------------------

elif section == "All 12 Business Questions":

    st.header("All 12 Business Questions and Answers")

    answers = [
        ("Q1. Total delivered orders after cleaning",
         "316,981 delivered non-test orders."),

        ("Q2. Net GMV by city",
         "Bengaluru ₹32,123,771.74 | Mumbai ₹29,164,027.49 | "
         "Gurugram ₹17,017,372.66 | Hyderabad ₹16,815,852.52"),

        ("Q3. Night share of orders since launch",
         "16.89%."),

        ("Q4. Night vs day average order value",
         "Night ₹475.08 | Day ₹575.30."),

        ("Q5. Night vs day on-time delivery",
         "Night 80.31% | Day 66.58%."),

        ("Q6. Night vs day contribution margin",
         "Night ₹-21.52 | Day ₹97.17 per order."),

        ("Q7. City with most negative night margin",
         "Hyderabad: ₹-52.14 per order."),

        ("Q8. Night repeat customer rate",
         "85.72%."),

        ("Q9. Night vs day refund rate",
         "Night 2.72% | Day 1.81%."),

        ("Q10. Duplicate order rows removed",
         "3,702 rows."),

        ("Q11. Raw UTC timestamp rows",
         "102,224 rows."),

        ("Q12. Free delivery experiment lift",
         "14.85% increase in night orders per assigned user.")
    ]

    for question, answer in answers:
        with st.expander(question):
            st.write(answer)

    st.divider()

    st.subheader("Business Recommendations")

    st.markdown("""
    1. Review night delivery costs to reduce losses per order.
    2. Investigate Hyderabad's negative night contribution margin.
    3. Study night repeat customers to improve retention.
    4. Test targeted and capped delivery incentives instead of
       blanket free delivery.
    5. Monitor refund rates and delivery performance separately
       for night and day.
    """)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Zippto Night Owl | Data Analytics Project | "
    "Python • Pandas • Streamlit • Plotly"
)

st.caption(
    "Public dashboard uses aggregated results only. "
    "No individual customer or order-level records are displayed."
)
