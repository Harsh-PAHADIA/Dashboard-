# Module 4: Error & Data Quality Logs
import streamlit as st
import plotly.express as px
from src.utils import data_processor
from src.utils.i18n import get_lang

def render(df, lang="en"):
    t = lambda key: get_lang(key, lang)

    st.title(t('error_title'))
    st.markdown(t("error_subtitle"))
    st.markdown("---")

    # --- Sidebar Filters ---
    st.sidebar.divider()
    st.sidebar.header(t("error_filter_header"))

    all_depts = sorted(df['department'].unique())
    selected_depts = st.sidebar.multiselect(t("error_dept_label"), all_depts, default=all_depts, key="error_depts")

    severities = ['High', 'Medium', 'Low']
    selected_severity = st.sidebar.multiselect(t("error_severity_label"), severities, default=severities)

    # Apply Filters
    filtered_df = data_processor.filter_error_data(df, selected_depts, selected_severity)

    if filtered_df.empty:
        st.warning(f"⚠️ {t('no_data')}")
        return

    # --- KPIs ---
    total_errors, high_severity, most_common = data_processor.get_error_kpis(filtered_df)

    col1, col2, col3 = st.columns(3)
    col1.metric(t("error_kpi_total"), total_errors, help=t("error_kpi_total_help"))
    col2.metric(t("error_kpi_critical"), high_severity,
                delta=f"{high_severity}" if high_severity > 0 else None,
                delta_color="inverse", help=t("error_kpi_critical_help"))
    col3.metric(t("error_kpi_primary"), most_common, help=t("error_kpi_primary_help"))

    st.markdown("---")

    # --- Visualizations ---
    row1_col1, row1_col2 = st.columns(2)

    with row1_col1:
        type_counts = filtered_df['error_type'].value_counts().reset_index()
        fig_type = px.bar(type_counts, x='count', y='error_type',
                         orientation='h', title=t("error_chart_type"),
                         color='count', color_continuous_scale='Reds')
        fig_type.update_layout(showlegend=False)
        st.plotly_chart(fig_type, use_container_width=True)

    with row1_col2:
        fig_sev = px.pie(filtered_df, names='severity',
                        title=t("error_chart_severity"),
                        color='severity',
                        color_discrete_map={'High':'#c0392b', 'Medium':'#e67e22', 'Low':'#f1c40f'})
        st.plotly_chart(fig_sev, use_container_width=True)

    # Errors over time by department
    filtered_df = filtered_df.copy()
    filtered_df['date_only'] = filtered_df['timestamp'].dt.date
    timeline_df = filtered_df.groupby(['date_only', 'department']).size().reset_index(name='error_count')
    fig_line = px.line(timeline_df, x='date_only', y='error_count', color='department',
                      title=t("error_chart_trend"),
                      labels={'error_count': t("error_axis_freq"), 'date_only': t("error_axis_timeline")},
                      markers=True,
                      template="plotly_dark")
    st.plotly_chart(fig_line, use_container_width=True)

    # Raw Data Table
    st.markdown(t("error_table_title"))
    styled_df = filtered_df.sort_values('timestamp', ascending=False).head(20)
    st.dataframe(styled_df[['timestamp', 'department', 'error_type', 'severity']], use_container_width=True)