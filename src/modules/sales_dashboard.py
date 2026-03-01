# Module 1: Sales Analytics
import streamlit as st
import plotly.express as px
from src.utils import data_processor
from src.utils.i18n import get_lang

def render(df, lang="en"):
    t = lambda key: get_lang(key, lang)

    st.title(t('sales_title'))
    st.markdown(t("sales_subtitle"))
    st.markdown("---")

    # --- Sidebar Filters ---
    st.sidebar.divider()
    st.sidebar.header(t("sales_filter_header"))

    min_date = df['date'].min().date()
    max_date = df['date'].max().date()

    date_range = st.sidebar.date_input(
        t("sales_date_label"),
        [min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )

    # Handle single or range date selection (Streamlit returns tuple or single date)
    if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        single = date_range[0] if isinstance(date_range, (list, tuple)) else date_range
        start_date = end_date = single

    all_regions = sorted(df['region'].unique())
    all_categories = sorted(df['category'].unique())

    selected_regions = st.sidebar.multiselect(t("sales_region_label"), all_regions, default=all_regions)
    selected_categories = st.sidebar.multiselect(t("sales_category_label"), all_categories, default=all_categories)

    # Apply Filters via central processor
    filtered_df = data_processor.filter_sales_data(df, start_date, end_date, selected_regions, selected_categories)

    if filtered_df.empty:
        st.warning(f"⚠️ {t('no_data')}")
        return

    # --- KPIs ---
    total_rev, total_qty, avg_order = data_processor.get_sales_kpis(filtered_df)

    col1, col2, col3 = st.columns(3)
    col1.metric(t("sales_kpi_revenue"), f"${total_rev:,.0f}", help=t("sales_kpi_revenue_help"))
    col2.metric(t("sales_kpi_units"), f"{total_qty:,}", help=t("sales_kpi_units_help"))
    col3.metric(t("sales_kpi_avg_order"), f"${avg_order:,.2f}", help=t("sales_kpi_avg_help"))

    st.markdown("---")

    # --- Visualizations ---
    row1_col1, row1_col2 = st.columns([2, 1])

    with row1_col1:
        daily_rev = filtered_df.groupby(filtered_df['date'].dt.date)['total_revenue'].sum().reset_index()
        fig_time = px.line(daily_rev, x='date', y='total_revenue',
                           title=t("sales_chart_trend"),
                           labels={'total_revenue': t("sales_axis_revenue"), 'date': t("sales_axis_timeline")},
                           template="plotly_dark")
        fig_time.update_traces(line_color='#2ecc71', line_width=3)
        fig_time.update_layout(hovermode="x unified")
        st.plotly_chart(fig_time, use_container_width=True)

    with row1_col2:
        fig_region = px.pie(filtered_df, values='total_revenue', names='region',
                           title=t("sales_chart_region"),
                           hole=0.5,
                           color_discrete_sequence=px.colors.sequential.Tealgrn)
        st.plotly_chart(fig_region, use_container_width=True)

    row2_col1, row2_col2 = st.columns(2)

    with row2_col1:
        cat_rev = filtered_df.groupby('category')['total_revenue'].sum().sort_values(ascending=True).reset_index()
        fig_cat = px.bar(cat_rev, x='total_revenue', y='category',
                         orientation='h', title=t("sales_chart_category"),
                         labels={'total_revenue': t("sales_axis_total_sales"), 'category': t("sales_axis_category")},
                         color='total_revenue', color_continuous_scale='GnBu')
        fig_cat.update_layout(showlegend=False)
        st.plotly_chart(fig_cat, use_container_width=True)

    with row2_col2:
        fig_scatter = px.scatter(filtered_df, x='quantity', y='total_revenue',
                                color='category', size='total_revenue',
                                hover_name='order_id',
                                title=t("sales_chart_scatter"),
                                labels={'quantity': t("sales_axis_quantity"), 'total_revenue': t("sales_axis_value")},
                                opacity=0.7)
        st.plotly_chart(fig_scatter, use_container_width=True)