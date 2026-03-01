import streamlit as st
from src.database import db_manager
from src.modules import sales_dashboard, production_load, order_analytics, error_logs, report_gen
from src.utils.i18n import get_lang

# --- Page Configuration ---
st.set_page_config(
    page_title="ERP Insight | Manufacturing Dashboard",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS: Full Dark Theme ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* ── Global ── */
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        background-color: #0d1117 !important;
        color: #e6edf3 !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* ── Main content block ── */
    [data-testid="stMain"] > div,
    .main .block-container {
        background-color: #0d1117 !important;
        padding-top: 2rem;
    }

    /* ── Metric cards ── */
    div[data-testid="stMetric"] {
        background: #161b22 !important;
        border: 1px solid #30363d !important;
        border-radius: 14px !important;
        padding: 22px 26px !important;
        box-shadow: 0 4px 24px rgba(0,0,0,0.4) !important;
    }
    div[data-testid="stMetricLabel"] p,
    div[data-testid="stMetric"] label {
        color: #8b949e !important;
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.06em !important;
        text-transform: uppercase !important;
    }
    div[data-testid="stMetricValue"] {
        color: #f0f6fc !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
    }
    div[data-testid="stMetricDelta"] {
        color: #3fb950 !important;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] > div {
        background-color: #010409 !important;
        border-right: 1px solid #21262d !important;
    }
    section[data-testid="stSidebar"] * {
        color: #c9d1d9 !important;
    }
    section[data-testid="stSidebar"] .stRadio label {
        color: #c9d1d9 !important;
    }

    /* ── Headings ── */
    h1, h2, h3, h4, h5, h6 {
        color: #f0f6fc !important;
    }
    p, span, li {
        color: #c9d1d9 !important;
    }

    /* ── Markdown horizontal rules ── */
    hr {
        border-color: #21262d !important;
    }

    /* ── Plotly chart containers ── */
    .js-plotly-plot, .plot-container {
        border-radius: 12px;
        overflow: hidden;
    }

    /* ── Streamlit info/warning/success boxes ── */
    div[data-testid="stAlert"] {
        background-color: #161b22 !important;
        border-radius: 10px !important;
        border: 1px solid #30363d !important;
        color: #e6edf3 !important;
    }

    /* ── Input widgets ── */
    div[data-baseweb="input"] input,
    div[data-baseweb="select"] div,
    div[data-baseweb="textarea"] textarea {
        background-color: #161b22 !important;
        color: #e6edf3 !important;
        border: 1px solid #30363d !important;
    }
    .stMultiSelect [data-baseweb="tag"] {
        background-color: #1f6feb !important;
        color: white !important;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #161b22 !important;
        border-radius: 10px 10px 0 0;
        gap: 4px;
        padding: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent !important;
        color: #8b949e !important;
        border-radius: 8px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #21262d !important;
        color: #f0f6fc !important;
    }

    /* ── DataFrames ── */
    .stDataFrame, [data-testid="stDataFrame"] {
        background-color: #161b22 !important;
        border: 1px solid #30363d !important;
        border-radius: 10px !important;
    }

    /* ── Buttons ── */
    .stButton > button, .stDownloadButton > button {
        background-color: #1f6feb !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.5rem 1.2rem !important;
        transition: background 0.2s ease !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #388bfd !important;
    }

    /* ── Date input, select boxes ── */
    [data-testid="stDateInput"] input,
    [data-testid="stSelectbox"] div[data-baseweb="select"] {
        background-color: #161b22 !important;
        color: #e6edf3 !important;
        border-color: #30363d !important;
    }

    /* ── Dividers ── */
    [data-testid="stDivider"] {
        border-color: #21262d !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- Language Selector (top of sidebar) ---
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2855/2855146.png", width=80)

lang_choice = st.sidebar.radio(
    "Language / 言語",
    options=["English", "日本語"],
    horizontal=True,
    key="language"
)
lang = "en" if lang_choice == "English" else "ja"

# --- Sidebar Navigation ---
st.sidebar.title(get_lang("app_title", lang))
st.sidebar.markdown(get_lang("app_subtitle", lang))
st.sidebar.divider()

nav_pages = [
    get_lang("nav_sales", lang),
    get_lang("nav_production", lang),
    get_lang("nav_orders", lang),
    get_lang("nav_errors", lang),
    get_lang("nav_reports", lang),
]

page = st.sidebar.radio(get_lang("nav_label", lang), nav_pages, index=0)

st.sidebar.divider()
st.sidebar.info(get_lang("system_status", lang))

# --- Helper: Load Data (with Caching) ---
@st.cache_data(ttl=3600)  # Cache for 1 hour
def load_all_data():
    sales_df = db_manager.fetch_sales_data()
    prod_df = db_manager.fetch_production_data()
    error_df = db_manager.fetch_error_logs()
    return sales_df, prod_df, error_df

# Load datasets
sales_data, prod_data, error_data = load_all_data()

# --- Page Routing ---
if page == get_lang("nav_sales", lang):
    sales_dashboard.render(sales_data, lang)

elif page == get_lang("nav_production", lang):
    production_load.render(prod_data, lang)

elif page == get_lang("nav_orders", lang):
    order_analytics.render(prod_data, lang)

elif page == get_lang("nav_errors", lang):
    error_logs.render(error_data, lang)

elif page == get_lang("nav_reports", lang):
    report_gen.render(sales_data, prod_data, error_data, lang)