# Zippto Night Owl – Night-Time Delivery Business Analysis

## Project Overview

Zippto is a 10-minute grocery delivery platform that introduced night-time delivery between **12:00 AM and 4:00 AM** across four cities.

This project analyses whether night-time delivery creates sustainable business value or increases operating losses. It also evaluates a free-delivery experiment to understand its impact on customer behaviour and profitability.

The analysis uses 16 weeks of order data, including eight weeks after the night-delivery launch.

## Business Objectives

- Evaluate night-time and daytime order performance.
- Analyse revenue, discounts, refunds, and contribution margins.
- Compare performance across four cities.
- Measure night-time customer repeat behaviour.
- Evaluate the impact of free delivery using an experiment.
- Provide data-driven recommendations to improve profitability.

## Dataset

The project uses the following datasets:

- Orders
- Customers
- Riders
- Stores
- Experiment assignments
- Rider cost by hour
- Business cost information

**Cities analysed:** Bengaluru, Mumbai, Gurugram, and Hyderabad.

**Night-time definition:** Orders placed from 12:00 AM up to, but not including, 4:00 AM IST.

**Launch date:** 28 September 2026.

## Tools and Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- Streamlit
- Plotly
- Statistical analysis
- Data cleaning and exploratory data analysis

## Project Workflow

1. Explored the raw datasets and identified data-quality issues.
2. Removed duplicate order records.
3. Standardised city names.
4. Converted timestamps into Indian Standard Time (IST).
5. Identified night-time and daytime orders.
6. Excluded test orders and prepared delivered-order data.
7. Analysed business metrics and unit economics.
8. Evaluated the free-delivery experiment.
9. Prepared a data-quality report and CFO recommendation.
10. Developed an interactive Streamlit dashboard.

## Key Business Findings

| Metric | Result |
|---|---:|
| Clean delivered orders (all periods) | 316,981 |
| Delivered orders since launch | 173,726 |
| Night orders since launch | 29,343 |
| Night order share | 16.89% |
| Night average order value | ₹475.08 |
| Day average order value | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night repeat customer rate | 85.72% |
| Night contribution per order | -₹21.52 |
| Day contribution per order | ₹97.17 |

## City-Level Profitability

Night-time contribution per delivered order:

| City | Contribution per Night Order |
|---|---:|
| Bengaluru | -₹1.77 |
| Mumbai | -₹9.41 |
| Gurugram | -₹50.65 |
| Hyderabad | -₹52.14 |

Hyderabad has the most negative night-time contribution per order.

## Free-Delivery Experiment

The experiment compared customers assigned to a control group with customers assigned to a free-delivery group.

Key results:

- Night orders per assigned user increased by 14.85% in the free-delivery group.
- Conversion difference was not statistically significant.
- Average order value showed no meaningful difference.
- Variable contribution per assigned user was ₹40.30 for control and ₹27.82 for free delivery.
- The weekly order-frequency advantage declined over the experiment period and was nearly zero in week eight.

**Conclusion:** Free delivery increased order frequency but reduced contribution. A blanket free-delivery strategy is not supported by the experiment's economics.

## Business Recommendation

- Avoid offering free delivery to every night-time customer.
- Improve night-time profitability, especially in Hyderabad and Gurugram.
- Continue evaluating high-repeat night customers.
- Test targeted promotions instead of blanket discounts.
- Monitor contribution margin, delivery costs, and customer retention.

## Project Structure

```text
Zippto_Night_Owl/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│   ├── 01_explore_data.py
│   ├── 02_deduplicate_orders.py
│   ├── 03_check_city_names.py
│   ├── 04_clean_city_names.py
│   ├── 05_clean_timestamps.py
│   ├── 06_identify_night_orders.py
│   ├── 07_check_status_and_test_orders.py
│   ├── 08_prepare_analysis_data.py
│   ├── 09_core_business_metrics.py
│   ├── 10_remaining_business_questions.py
│   ├── 11_inspect_experiment_data.py
│   ├── 12_experiment_basic_metrics.py
│   ├── 13_experiment_significance.py
│   ├── 14_experiment_weekly_trend.py
│   ├── 15_inspect_experiment_costs.py
│   ├── 16_inspect_night_stores.py
│   ├── 17_experiment_profitability.py
│   ├── 18_experiment_final_summary.py
│   ├── 19_unit_economics_hour_city.py
│   ├── 20_data_quality_report.py
│   ├── 21_cfo_memo.md
│   ├── 22_ai_judgment.md
│   └── app.py
│
├── requirements.txt
└── README.md
```

## How to Run the Project

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Streamlit dashboard

From the project root directory:

```bash
streamlit run notebooks/app.py
```

### 3. Open the dashboard

Streamlit will display a local URL in the terminal. Open that URL in your browser.

## Deliverables

- Data cleaning and quality analysis
- Business metrics and answers to 12 business questions
- Unit economics analysis by city and hour
- Free-delivery experiment analysis
- CFO recommendation memo
- AI judgment documentation
- Interactive Streamlit dashboard

## Conclusion

The analysis shows that night-time delivery has strong customer repeat behaviour, but its current unit economics are negative. Free delivery increases order frequency but further reduces contribution.

The business should focus on targeted customer incentives and city-level operational improvements rather than expanding blanket discounts.

---

**Project:** Zippto Night Owl  
**Domain:** Data Analytics  
**Tools:** Python, Pandas, NumPy, Streamlit, Plotly