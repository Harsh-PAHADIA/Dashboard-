# Module 2: Production Load
import streamlit as st
import plotly.express as px
from src.utils import data_processor
from src.utils.i18n import get_lang

def render(df, lang="en"):
    t = lambda key: get_lang(key, lang)

    st.title(t('prod_title'))
    st.markdown(t("prod_subtitle"))
    st.markdown("---")

    # --- Sidebar Filters ---
    st.sidebar.divider()
    st.sidebar.header(t("prod_filter_header"))

    all_depts = sorted(df['department'].unique())
    selected_depts = st.sidebar.multiselect(t("prod_dept_label"), all_depts, default=all_depts)

    # Apply Filters
    filtered_df = data_processor.filter_production_data(df, selected_depts)

    if filtered_df.empty:
        st.warning(f"⚠️ {t('no_data')}")
        return

    # --- KPIs ---
    avg_util, active_jobs, pending_jobs = data_processor.get_production_kpis(filtered_df)

    col1, col2, col3 = st.columns(3)
    col1.metric(t("prod_kpi_util"), f"{avg_util:.1f}%", help=t("prod_kpi_util_help"))
    col2.metric(t("prod_kpi_active"), active_jobs, help=t("prod_kpi_active_help"))
    col3.metric(t("prod_kpi_backlog"), pending_jobs, help=t("prod_kpi_backlog_help"))

    st.markdown("---")

    # --- Visualizations ---
    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        dept_util = filtered_df.groupby('department')['utilization_rate'].mean().reset_index()
        fig_util = px.bar(dept_util, x='department', y='utilization_rate',
                          title=t("prod_chart_util"),
                          labels={'utilization_rate': t("prod_axis_util"), 'department': t("prod_axis_dept")},
                          color='utilization_rate', color_continuous_scale='YlGnBu',
                          range_y=[0, 100])
        st.plotly_chart(fig_util, use_container_width=True)

    with row1_col2:
        fig_status = px.sunburst(filtered_df, path=['department', 'status'],
                                values='utilization_rate',
                                title=t("prod_chart_sunburst"),
                                color='status',
                                color_discrete_map={'Completed':'#27ae60', 'Processing':'#2980b9',
                                                   'Pending':'#f1c40f', 'Delayed':'#e74c3c', 'Cancelled':'#95a5a6'})
    st.plotly_chart(fig_status, use_container_width=True)

    # Utilization Over Time
    daily_util = filtered_df.groupby(filtered_df['start_date'].dt.date)['utilization_rate'].mean().reset_index()
    fig_timeline = px.area(daily_util, x='start_date', y='utilization_rate',
                           title=t("prod_chart_trend"),
                           labels={'utilization_rate': t("prod_axis_util"), 'start_date': t("prod_axis_timeline")},
                           template="plotly_dark")
    fig_timeline.update_traces(line_color='#8e44ad', fillcolor='rgba(142, 68, 173, 0.2)')
    st.plotly_chart(fig_timeline, use_container_width=True)