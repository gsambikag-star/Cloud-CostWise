
import json
from pathlib import Path

import pandas as pd
import streamlit as st

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="Cloud CostWise",
    page_icon="☁️",
    layout="wide"
)

# ---------------- LOAD PRICING DATA ----------------
CONFIG_PATH = Path(__file__).parent / "data" / "pricing_config.json"

with open(CONFIG_PATH, "r") as file:
    pricing = json.load(file)

st.title("☁️ Cloud CostWise")
st.subheader("Cloud Infrastructure Cost Estimator")
st.write(
    "Estimate monthly cloud infrastructure expenses, "
    "compare deployment models and manage your budget."
)

st.caption("Pricing uses editable illustrative USD assumptions.")

# ---------------- SIDEBAR INPUTS ----------------
st.sidebar.header("⚙️ Infrastructure Configuration")

compute_hours = st.sidebar.number_input(
    "Total virtual server hours per month",
    min_value=0.0,
    max_value=10000.0,
    value=1000.0,
    step=50.0
)
storage_gb = st.sidebar.number_input(
    "Storage volume (GB)",
    min_value=0.0, value=50.0, step=5.0
)

database_instances = st.sidebar.number_input(
    "Database instances",
    min_value=0, value=2, step=1
)

egress_gb = st.sidebar.number_input(
    "Network egress (GB)",
    min_value=0.0, value=150.0, step=10.0
)

budget = st.sidebar.number_input(
    "Monthly budget ($)",
    min_value=1.0, value=100.0, step=10.0
)

st.sidebar.divider()
st.sidebar.subheader("Serverless Configuration")

requests_million = st.sidebar.number_input(
    "Monthly requests (millions)",
    min_value=0.0, value=2.0, step=0.5
)

execution_gb_seconds = st.sidebar.number_input(
    "Monthly execution (GB-seconds)",
    min_value=0.0, value=500000.0, step=10000.0
)

# ---------------- VM COST CALCULATION ----------------
compute_billable = max(
    0, compute_hours - pricing["free_compute_hours"]
)

storage_billable = max(
    0, storage_gb - pricing["free_storage_gb"]
)

database_billable = max(
    0, database_instances - pricing["free_database_instances"]
)

egress_billable = max(
    0, egress_gb - pricing["free_egress_gb"]
)

compute_cost = compute_billable * pricing["compute_hourly"]
storage_cost = storage_billable * pricing["storage_per_gb"]
database_cost = database_billable * pricing["database_monthly"]
egress_cost = egress_billable * pricing["egress_per_gb"]

on_demand_total = (
    compute_cost + storage_cost +
    database_cost + egress_cost
)

reserved_compute = (
    compute_cost * (1 - pricing["reserved_discount"])
)

reserved_total = (
    reserved_compute + storage_cost +
    database_cost + egress_cost
)

# ---------------- SERVERLESS COST ----------------
serverless_requests = max(
    0, requests_million - pricing["free_serverless_requests"] / 1000000
)

serverless_execution = max(
    0, execution_gb_seconds -
    pricing["free_serverless_gb_seconds"]
)

serverless_total = (
    serverless_requests *
    pricing["serverless_per_million_requests"]
    +
    serverless_execution *
    pricing["serverless_per_gb_second"]
    +
    storage_cost + egress_cost
)

# ---------------- DASHBOARD ----------------
st.divider()
st.header("📊 Monthly Cost Estimation")

col1, col2, col3 = st.columns(3)

col1.metric("On-Demand VM Cost", f"${on_demand_total:.2f}")
col2.metric("Reserved VM Cost", f"${reserved_total:.2f}")
col3.metric("Serverless Cost", f"${serverless_total:.2f}")

# ---------------- COST BREAKDOWN ----------------
st.subheader("Infrastructure Cost Breakdown")

breakdown = pd.DataFrame({
    "Component": [
        "Compute",
        "Storage",
        "Database",
        "Network Egress"
    ],
    "Billable Usage": [
        compute_billable,
        storage_billable,
        database_billable,
        egress_billable
    ],
    "Estimated Cost ($)": [
        compute_cost,
        storage_cost,
        database_cost,
        egress_cost
    ]
})

st.dataframe(breakdown, use_container_width=True)

st.bar_chart(
    breakdown.set_index("Component")["Estimated Cost ($)"]
)

# ---------------- COMPARISON ----------------
st.divider()
st.header("⚖️ Deployment Model Comparison")

comparison = pd.DataFrame({
    "Deployment Model": [
        "On-Demand Virtual Machine",
        "Reserved Virtual Machine",
        "Serverless"
    ],
    "Monthly Cost ($)": [
        on_demand_total,
        reserved_total,
        serverless_total
    ]
})

st.dataframe(comparison, use_container_width=True)

st.bar_chart(
    comparison.set_index("Deployment Model")
)

cheapest = comparison.loc[
    comparison["Monthly Cost ($)"].idxmin()
]

st.success(
    f"Lowest estimated cost: {cheapest['Deployment Model']} "
    f"at ${cheapest['Monthly Cost ($)']:.2f} per month."
)

# ---------------- BUDGET ALERTS ----------------
st.divider()
st.header("🚨 Budget Monitoring")

if on_demand_total > budget:
    st.error(
        f"Budget exceeded! Your on-demand estimate is "
        f"${on_demand_total:.2f}, above your ${budget:.2f} budget."
    )
elif on_demand_total >= budget * 0.8:
    st.warning(
        f"Your estimated cost is ${on_demand_total:.2f}. "
        "You have used at least 80% of your budget."
    )
else:
    st.success(
        f"You are within budget. Remaining: "
        f"${budget - on_demand_total:.2f}"
    )

# ---------------- RECOMMENDATIONS ----------------
st.header("💡 Cost Optimization Recommendations")

recommendations = []

if compute_hours > pricing["free_compute_hours"]:
    recommendations.append(
        "Review server running hours and stop unused instances."
    )

if storage_gb > pricing["free_storage_gb"]:
    recommendations.append(
        "Review unused storage and consider lifecycle policies."
    )

if database_instances > pricing["free_database_instances"]:
    recommendations.append(
        "Consolidate database instances where practical."
    )

if egress_gb > pricing["free_egress_gb"]:
    recommendations.append(
        "Optimize network transfers and reduce unnecessary data egress."
    )

if reserved_total < on_demand_total:
    recommendations.append(
        "Consider reserved capacity for predictable workloads."
    )

if not recommendations:
    recommendations.append(
        "Your current configuration is within the illustrative free allowances."
    )

for recommendation in recommendations:
    st.write("✅", recommendation)

# ---------------- DOWNLOAD REPORT ----------------
st.divider()
st.header("📥 Download Cost Estimation Report")

report = comparison.copy()
report.loc[len(report)] = ["Monthly Budget", budget]

csv_data = report.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Cost Report (CSV)",
    data=csv_data,
    file_name="cloud_cost_report.csv",
    mime="text/csv"
)

# ---------------- FOOTER ----------------
st.divider()
st.caption(
    "Cloud CostWise | CodeNova Cloud Computing Internship | "
    "Educational cost estimation tool"
)