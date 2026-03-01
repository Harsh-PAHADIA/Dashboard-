import pandas as pd
import streamlit as st

@st.cache_data(ttl=3600)
def filter_sales_data(df, start_date, end_date, selected_regions, selected_categories):
    """Filter sales data based on user input."""
    mask = (
        (df['date'].dt.date >= start_date) & 
        (df['date'].dt.date <= end_date) & 
        (df['region'].isin(selected_regions)) & 
        (df['category'].isin(selected_categories))
    )
    return df[mask]

@st.cache_data(ttl=3600)
def get_sales_kpis(df):
    """Calculate KPIs for sales data."""
    if df.empty:
        return 0, 0, 0
    total_rev = df['total_revenue'].sum()
    total_qty = df['quantity'].sum()
    avg_order = df['total_revenue'].mean()
    return total_rev, total_qty, avg_order

@st.cache_data(ttl=3600)
def filter_production_data(df, selected_depts):
    """Filter production data by department."""
    return df[df['department'].isin(selected_depts)]

@st.cache_data(ttl=3600)
def get_production_kpis(df):
    """Calculate KPIs for production data."""
    if df.empty:
        return 0, 0, 0
    avg_util = df['utilization_rate'].mean()
    active_jobs = len(df[df['status'] == 'Processing'])
    pending_jobs = len(df[df['status'].isin(['Pending', 'Delayed'])])
    return avg_util, active_jobs, pending_jobs

@st.cache_data(ttl=3600)
def get_order_kpis(df):
    """Calculate KPIs for order completion."""
    if df.empty:
        return 0, 0, 0
    total_orders = len(df)
    completed = len(df[df['status'] == 'Completed'])
    comp_rate = (completed / total_orders * 100) if total_orders > 0 else 0
    avg_lead = df['lead_time_days'].mean()
    return total_orders, comp_rate, avg_lead

@st.cache_data(ttl=3600)
def filter_error_data(df, selected_depts, selected_severity):
    """Filter error logs."""
    return df[(df['department'].isin(selected_depts)) & (df['severity'].isin(selected_severity))]

@st.cache_data(ttl=3600)
def get_error_kpis(df):
    """Calculate KPIs for error logs."""
    if df.empty:
        return 0, 0, "N/A"
    total_errors = len(df)
    high_severity = len(df[df['severity'] == 'High'])
    most_common = df['error_type'].mode()[0] if not df.empty else "N/A"
    return total_errors, high_severity, most_common
