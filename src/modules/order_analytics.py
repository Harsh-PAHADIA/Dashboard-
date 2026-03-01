# Module 3: Order Completion Analytics
import streamlit as st
import plotly.express as px
import pandas as pd
from src.utils import data_processor
from src.utils.i18n import get_lang

def render(df, lang="en"):
    t = lambda key: get_lang(key, lang)

    st.title(t('order_title'))
    st.markdown(t("order_subtitle"))
    st.markdown("---")

    # --- Sidebar Filters ---
    st.sidebar.divider()
    st.sidebar.header(t("order_filter_header"))

    all_depts = sorted(df['department'].unique())
    selected_depts = st.sidebar.multiselect(t("order_dept_label"), all_depts, default=all_depts, key="order_depts")

    # Apply Filters
    filtered_df = data_processor.filter_production_data(df, selected_depts)

    if filtered_df.empty:
        st.warning(f"⚠️ {t('no_data')}")
        return

    # --- KPIs ---
    total_orders, comp_rate, avg_lead = data_processor.get_order_kpis(filtered_df)

    lead_display = (f"{avg_lead:.1f} {t('order_kpi_lead_unit')}"
                    if not pd.isna(avg_lead) else t("order_kpi_lead_na"))

    col1, col2, col3 = st.columns(3)
    col1.metric(t("order_kpi_total"), total_orders, help=t("order_kpi_total_help"))
    col2.metric(t("order_kpi_rate"), f"{comp_rate:.1f}%", help=t("order_kpi_rate_help"))
    col3.metric(t("order_kpi_lead"), lead_display, help=t("order_kpi_lead_help"))

    st.markdown("---")

    # --- Visualizations ---
    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        status_counts = filtered_df['status'].value_counts().reset_index()
        fig_status = px.pie(status_counts, values='count', names='status',
                           title=t("order_chart_status"),
                           color='status',
                           color_discrete_map={'Completed':'#27ae60', 'Processing':'#2980b9',
                                              'Pending':'#f1c40f', 'Delayed':'#e74c3c', 'Cancelled':'#95a5a6'})
        fig_status.update_layout(showlegend=False)
        st.plotly_chart(fig_status, use_container_width=True)

    with row1_col2:
        if not filtered_df['lead_time_days'].isna().all():
            fig_lead = px.box(filtered_df.dropna(subset=['lead_time_days']),
                             x='department', y='lead_time_days',
                             title=t("order_chart_lead"),
                             color='department',
                             color_discrete_sequence=px.colors.qualitative.T10)
            st.plotly_chart(fig_lead, use_container_width=True)
        else:
            st.info(f"ℹ️ {t('order_no_lead')}")

    # Utilization vs Lead Time scatter
    if not filtered_df['lead_time_days'].isna().all():
        fig_perf = px.scatter(filtered_df.dropna(subset=['lead_time_days']),
                             x='utilization_rate', y='lead_time_days',
                             color='status', size='utilization_rate',
                             hover_name='job_id',
                             title=t("order_chart_scatter"),
                             labels={'utilization_rate': t("order_axis_load"),
                                     'lead_time_days': t("order_axis_lead")},
                             color_discrete_map={'Completed':'#27ae60', 'Delayed':'#e74c3c'})
        st.plotly_chart(fig_perf, use_container_width=True)