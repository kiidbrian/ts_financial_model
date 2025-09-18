import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta

# Title
st.title("Traffic Shawarma Financial Model")
st.write("Interactive projections for sales, expenses, profit, and CapEx payback. Cumulative profit stops at 0 post-payback.")

# Sidebar Inputs
st.sidebar.header("Assumptions")
scenario = st.sidebar.selectbox("Select Scenario", ["Base", "Optimistic", "Pessimistic"])
projection_type = st.sidebar.selectbox("Projection Type", ["Monthly", "Weekly"])

# Set scenario defaults
if scenario == "Optimistic":
    defaults = {"momo_low": 5000, "momo_high": 6000, "cash_low": 4000, "cash_high": 5000, 
                "bolt_low": 4000, "bolt_high": 5000, "cogs_low": 45.0, "cogs_high": 50.0, "growth_rate": 10.0}
elif scenario == "Pessimistic":
    defaults = {"momo_low": 4000, "momo_high": 4500, "cash_low": 3000, "cash_high": 3500, 
                "bolt_low": 3000, "bolt_high": 3500, "cogs_low": 55.0, "cogs_high": 65.0, "growth_rate": -5.0}
else:  # Base
    defaults = {"momo_low": 4000, "momo_high": 6000, "cash_low": 3000, "cash_high": 5000, 
                "bolt_low": 3000, "bolt_high": 5000, "cogs_low": 50.0, "cogs_high": 60.0, "growth_rate": 0.0}

start_date = st.sidebar.date_input("Start Date", datetime(2025, 9, 17))
periods = st.sidebar.slider("Projection Periods", min_value=1, max_value=24 if projection_type == "Monthly" else 52, value=12, step=1)
growth_rate = st.sidebar.slider("Annual Growth Rate %", min_value=-10.0, max_value=20.0, value=defaults["growth_rate"], step=0.1) / 100
capex = st.sidebar.slider("CapEx One-Time (GHS)", min_value=0.0, max_value=500000.0, value=210000.0, step=10000.0)

momo_low = st.sidebar.slider("Momo Weekly Sales Low (GHS)", min_value=3000, max_value=7000, value=defaults["momo_low"], step=100)
momo_high = st.sidebar.slider("Momo Weekly Sales High (GHS)", min_value=3500, max_value=8000, value=defaults["momo_high"], step=100)
cash_low = st.sidebar.slider("Cash Weekly Sales Low (GHS)", min_value=2000, max_value=6000, value=defaults["cash_low"], step=100)
cash_high = st.sidebar.slider("Cash Weekly Sales High (GHS)", min_value=2500, max_value=7000, value=defaults["cash_high"], step=100)
bolt_low = st.sidebar.slider("Bolt Weekly Sales Low (GHS)", min_value=2000, max_value=6000, value=defaults["bolt_low"], step=100)
bolt_high = st.sidebar.slider("Bolt Weekly Sales High (GHS)", min_value=2500, max_value=7000, value=defaults["bolt_high"], step=100)

cogs_low = st.sidebar.slider("COGS % of Sales (Low)", min_value=40.0, max_value=70.0, value=defaults["cogs_low"], step=0.5) / 100
cogs_high = st.sidebar.slider("COGS % of Sales (High)", min_value=45.0, max_value=80.0, value=defaults["cogs_high"], step=0.5) / 100
salaries_monthly = st.sidebar.slider("Salaries Monthly Total (GHS)", min_value=2000, max_value=5000, value=3000, step=100)
electricity_weekly = st.sidebar.slider("Electricity Weekly (GHS)", min_value=50, max_value=200, value=100, step=10)
water_monthly = st.sidebar.slider("Water Monthly (GHS)", min_value=50, max_value=200, value=100, step=10)
internet_monthly = st.sidebar.slider("Internet Monthly (GHS)", min_value=100, max_value=300, value=200, step=10)
phone_monthly = st.sidebar.slider("Phone Credit Monthly (GHS)", min_value=50, max_value=200, value=100, step=10)

# Calculations
weeks_per_month = 4.33
avg_sales_weekly = ((momo_low + momo_high) / 2 + (cash_low + cash_high) / 2 + (bolt_low + bolt_high) / 2)
avg_cogs_pct = (cogs_low + cogs_high) / 2
base_period_sales = avg_sales_weekly * weeks_per_month if projection_type == "Monthly" else avg_sales_weekly
opex_per_period = (salaries_monthly + water_monthly + internet_monthly + phone_monthly + (electricity_weekly * weeks_per_month)) if projection_type == "Monthly" else (salaries_monthly + water_monthly + internet_monthly + phone_monthly) / weeks_per_month + electricity_weekly

# Generate DataFrame
freq = 'MS' if projection_type == "Monthly" else 'W'
dates = pd.date_range(start=start_date, periods=periods, freq=freq)
data = []
cumulative_profit = -capex  # start with capex outflow
payback_reached = False
payback_period_count = 0
for i, date in enumerate(dates):
    sales = base_period_sales * (1 + growth_rate) ** (i / (12 if projection_type == "Monthly" else 52))
    cogs = sales * avg_cogs_pct
    gross_profit = sales - cogs
    net_profit = gross_profit - opex_per_period

    # Cumulative logic: Add net profit until >=0, then set to 0
    if not payback_reached:
        cumulative_profit += net_profit
        if cumulative_profit > 0:
            payback_reached = True
            payback_period_count = i + 1
    else:
        cumulative_profit += net_profit

    momo_sales = (momo_low + momo_high) / 2 * sales / avg_sales_weekly
    cash_sales = (cash_low + cash_high) / 2 * sales / avg_sales_weekly
    bolt_sales = (bolt_low + bolt_high) / 2 * sales / avg_sales_weekly
    gross_margin = (gross_profit / sales * 100) if sales > 0 else 0
    opex_to_sales = (opex_per_period / sales * 100) if sales > 0 else 0
    breakeven_sales = opex_per_period / (1 - avg_cogs_pct) if (1 - avg_cogs_pct) > 0 else float('inf')
    data.append({
        'Period': date.strftime('%Y-%m' if projection_type == "Monthly" else '%Y-%W'),
        'Momo Sales (GHS)': round(momo_sales),
        'Cash Sales (GHS)': round(cash_sales),
        'Bolt Sales (GHS)': round(bolt_sales),
        'Total Sales (GHS)': round(sales),
        'COGS (GHS)': round(cogs),
        'Gross Profit (GHS)': round(gross_profit),
        'OpEx (GHS)': round(opex_per_period),
        'Net Profit (GHS)': round(net_profit),
        'Cumulative Net Profit (GHS)': round(cumulative_profit),
        'Gross Margin (%)': round(gross_margin, 1),
        'OpEx-to-Sales (%)': round(opex_to_sales, 1),
        'Breakeven Sales (GHS)': round(breakeven_sales)
    })
df = pd.DataFrame(data)

# Payback Calculation
payback_period = payback_period_count if payback_period_count > 0 else "Not Achieved"

# Outputs
st.subheader(f"{projection_type} Projections")
st.dataframe(df, use_container_width=True)

# Annual/Summary Metrics
st.subheader("Key Summary Metrics")
total_sales = df['Total Sales (GHS)'].sum()
total_net = df['Net Profit (GHS)'].sum()
avg_gross_margin = df['Gross Margin (%)'].mean()
avg_opex_ratio = df['OpEx-to-Sales (%)'].mean()
total_capex = capex
final_cumulative = df['Cumulative Net Profit (GHS)'].iloc[-1]


col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Sales", f" ₵{total_sales:,}")
col2.metric("Total Net Profit", f" ₵{total_net:,}")
col3.metric("Avg Gross Margin", f"{round(avg_gross_margin, 1)}%")
col4.metric("Avg OpEx-to-Sales", f"{round(avg_opex_ratio, 1)}%")

col1, col2, col3 = st.columns(3)
col1.metric("Total CapEx", f" ₵{total_capex:,}")
col2.metric("Final Cumulative Profit", f" ₵{final_cumulative:,}")
col3.metric("Payback Period", f"{payback_period} {projection_type.lower()}")

# Visuals
st.subheader("Visual Insights")
fig_line = px.line(df, x='Period', y=['Total Sales (GHS)', 'Net Profit (GHS)'], title=f"{projection_type} Sales & Profit Trends")
st.plotly_chart(fig_line, use_container_width=True)

fig_bar = px.bar(df, x='Period', y=['Momo Sales (GHS)', 'Cash Sales (GHS)', 'Bolt Sales (GHS)'], title=f"{projection_type} Sales by Outlet")
st.plotly_chart(fig_bar, use_container_width=True)

fig_area = px.area(df, x='Period', y=['COGS (GHS)', 'OpEx (GHS)', 'Net Profit (GHS)'], title=f"{projection_type} Cost Structure")
st.plotly_chart(fig_area, use_container_width=True)

# Sensitivity Analysis
st.subheader("Sensitivity Analysis: Net Profit Impact")
growth_rates = np.arange(-5, 10.1, 5.0) / 100
cogs_pcts = np.arange(45, 65.1, 5.0) / 100
sensitivity_data = []
for gr in growth_rates:
    row = []
    for cp in cogs_pcts:
        temp_sales = base_period_sales * sum((1 + gr) ** (i / (12 if projection_type == "Monthly" else 52)) for i in range(periods))
        temp_cogs = temp_sales * cp
        temp_net = temp_sales - temp_cogs - opex_per_period * periods
        row.append(round(temp_net))
    sensitivity_data.append(row)
sensitivity_df = pd.DataFrame(sensitivity_data, index=[f"{gr*100:.0f}%" for gr in growth_rates], columns=[f"{cp*100:.0f}%" for cp in cogs_pcts])
fig_heatmap = go.Figure(data=go.Heatmap(z=sensitivity_data, x=[f"{cp*100:.0f}%" for cp in cogs_pcts], y=[f"{gr*100:.0f}%" for gr in growth_rates], colorscale='Viridis'))
fig_heatmap.update_layout(title="Annual Net Profit by Growth & COGS %")
st.plotly_chart(fig_heatmap, use_container_width=True)

# Export
st.download_button(f"Download {projection_type} CSV", df.to_csv(index=False), f"tf_projections_{projection_type.lower()}.csv")

st.sidebar.markdown("---")
st.sidebar.info("Built for TS—cumulative profit stops at 0 after CapEx payback!")