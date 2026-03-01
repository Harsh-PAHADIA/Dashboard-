# Module 5: Report Generation
import streamlit as st
import pandas as pd
import io
from datetime import datetime
from src.utils.i18n import get_lang

def render(sales_df, prod_df, error_df, lang="en"):
    t = lambda key: get_lang(key, lang)

    st.title(t('report_title'))
    st.markdown(t("report_subtitle"))
    st.markdown("---")

    # --- Report Configuration ---
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader(t('report_settings_header'))
        report_name = st.text_input(
            t("report_filename_label"),
            value=f"ERP_Report_{datetime.now().strftime('%Y%m%d')}"
        )
        st.selectbox(t("report_format_label"), ["Excel (.xlsx)"], disabled=True)
        st.caption(t("report_format_note"))

    with col2:
        st.subheader(t('report_inventory_header'))
        st.info(f"""
        - **{t('report_sales_count')}:** {len(sales_df):,} {t('report_records')}
        - **{t('report_prod_count')}:** {len(prod_df):,} {t('report_records')}
        - **{t('report_error_count')}:** {len(error_df):,} {t('report_records')}
        """)

    st.markdown("---")

    # --- Excel Generation ---
    buffer = io.BytesIO()
    try:
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            sales_df.to_excel(writer, sheet_name='Sales Analytics', index=False)
            prod_df.to_excel(writer, sheet_name='Production Load', index=False)
            error_df.to_excel(writer, sheet_name='Error Logs', index=False)

        buffer.seek(0)

        st.download_button(
            label=t('report_download_btn'),
            data=buffer,
            file_name=f"{report_name}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
        st.success(t('report_ready'))
    except Exception as e:
        st.error(f"{t('report_error')}: {e}")

    st.markdown("---")

    # --- Data Preview ---
    st.subheader(t('report_preview_header'))
    tab1, tab2, tab3 = st.tabs([
        t('report_tab_sales'),
        t('report_tab_prod'),
        t('report_tab_errors')
    ])

    with tab1:
        st.dataframe(sales_df.head(100), use_container_width=True)
    with tab2:
        st.dataframe(prod_df.head(100), use_container_width=True)
    with tab3:
        st.dataframe(error_df.head(100), use_container_width=True)