"""
Theme configuration for NovaLink prototype.
Enterprise SaaS style: light background, soft shadows, rounded corners.
"""

import streamlit as st

def apply_theme():
    """Apply custom theme and page config."""
    st.set_page_config(
        page_title="NovaLink",
        page_icon="🌱",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    inject_css()

def inject_css():
    """Inject NovaLink enterprise CSS (cards, pills, KPIs, table, buttons)."""
    st.markdown("""
    <style>
    /* Base */
    .main {
        padding-top: 1.5rem;
        padding-left: 2rem;
        padding-right: 2rem;
        background-color: #fafbfc;
    }
    /* Card container */
    .nl-card {
        background: #ffffff;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        border: 1px solid #e8eaed;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
    }
    /* Pill-style filter / selector wrapper */
    .nl-pill {
        display: inline-block;
        background: #f1f3f4;
        border-radius: 999px;
        padding: 0.4rem 0.9rem;
        font-size: 0.875rem;
        color: #3c4043;
        border: 1px solid #e8eaed;
        margin-right: 0.5rem;
    }
    /* KPI mini card */
    .nl-kpi {
        background: #ffffff;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        border: 1px solid #e8eaed;
        padding: 0.9rem 1rem;
        min-height: 72px;
    }
    .nl-kpi .nl-kpi-label {
        font-size: 0.8rem;
        color: #5f6368;
        margin-bottom: 0.25rem;
    }
    .nl-kpi .nl-kpi-value {
        font-size: 1.35rem;
        font-weight: 700;
        color: #202124;
    }
    /* Table styling (for markdown tables or dataframe wrapper) */
    .nl-table-wrap {
        background: #ffffff;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
        border: 1px solid #e8eaed;
        overflow: hidden;
    }
    .nl-table-wrap table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.9rem;
    }
    .nl-table-wrap th {
        text-align: left;
        padding: 0.85rem 1rem;
        background: #f8f9fa;
        color: #5f6368;
        font-weight: 600;
        border-bottom: 1px solid #e8eaed;
    }
    .nl-table-wrap td {
        padding: 0.85rem 1rem;
        border-bottom: 1px solid #f1f3f4;
    }
    .nl-table-wrap tr:hover td {
        background: #fafbfc;
    }
    /* Primary button override (Streamlit) */
    .stButton > button[kind="primary"],
    .stButton > button[data-testid="baseButton-primary"] {
        background: linear-gradient(180deg, #1a73e8 0%, #1765cc 100%) !important;
        color: white !important;
        border-radius: 8px !important;
        font-weight: 500 !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05) !important;
        border: none !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="baseButton-primary"]:hover {
        box-shadow: 0 2px 4px rgba(26, 115, 232, 0.3) !important;
    }
    /* Secondary / default button */
    .stButton > button {
        border-radius: 8px !important;
        font-weight: 500 !important;
        border: 1px solid #dadce0 !important;
    }
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #f8f9fa !important;
    }
    [data-testid="stSidebar"] .stRadio > label {
        font-weight: 600;
        color: #202124;
    }
    /* Metric / KPI tile override for consistency */
    .stMetric {
        background: #ffffff;
        padding: 0.9rem 1rem;
        border-radius: 12px;
        border: 1px solid #e8eaed;
        box-shadow: 0 1px 3px rgba(0,0,0,0.06);
    }
    /* Insight box */
    .insight-box {
        background-color: #e8f5e9;
        border-left: 4px solid #34a853;
        padding: 1rem 1.25rem;
        border-radius: 8px;
        margin: 1rem 0;
        font-size: 0.9rem;
    }
    /* Badges */
    .badge, .nl-badge {
        display: inline-block;
        padding: 0.35rem 0.75rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        margin: 0.15rem 0;
    }
    .badge-high, .nl-badge-high { background: #e6f4ea; color: #137333; }
    .badge-medium, .nl-badge-medium { background: #fef7e0; color: #b06000; }
    .badge-low, .nl-badge-low { background: #fce8e6; color: #c5221f; }
    .badge-discount, .nl-badge-discount { background: #e8f0fe; color: #1967d2; }
    .badge-bundle, .nl-badge-bundle { background: #f3e8fd; color: #7c2dc2; }
    .badge-donate, .nl-badge-donate { background: #e6f4f4; color: #007b83; }
    /* Walkthrough */
    .walkthrough-highlight {
        position: relative;
        z-index: 1000;
        border: 2px solid #1a73e8;
        border-radius: 8px;
        box-shadow: 0 2px 8px rgba(26, 115, 232, 0.2);
        background: #fff;
        padding: 1rem;
        margin: 0.5rem 0;
    }
    /* Selectbox pill look (parent container) */
    div[data-testid="stSelectbox"] > div {
        border-radius: 999px;
    }
    </style>
    """, unsafe_allow_html=True)
