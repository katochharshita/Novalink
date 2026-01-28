"""
Theme configuration for NovaLink prototype.
"""

import streamlit as st

def apply_theme():
    """Apply custom theme styling."""
    st.set_page_config(
        page_title="NovaLink - Decision Intelligence for Food Waste Reduction",
        page_icon="🌱",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
    .main {
        padding-top: 2rem;
        padding-left: 2rem;
        padding-right: 2rem;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 1.25rem;
        border-radius: 0.5rem;
        border: 1px solid #e9ecef;
    }
    .insight-box {
        background-color: #e8f5e9;
        border-left: 4px solid #4caf50;
        padding: 1rem 1.5rem;
        border-radius: 0.5rem;
        margin: 1.5rem 0;
        font-size: 0.95rem;
    }
    .badge {
        display: inline-block;
        padding: 0.35rem 0.85rem;
        border-radius: 1rem;
        font-size: 0.8rem;
        font-weight: 600;
        margin: 0.2rem 0;
    }
    .badge-high {
        background-color: #4caf50;
        color: white;
    }
    .badge-medium {
        background-color: #ff9800;
        color: white;
    }
    .badge-low {
        background-color: #f44336;
        color: white;
    }
    .badge-discount {
        background-color: #2196f3;
        color: white;
    }
    .badge-bundle {
        background-color: #9c27b0;
        color: white;
    }
    .badge-donate {
        background-color: #00bcd4;
        color: white;
    }
    /* Add spacing between sections */
    .element-container {
        margin-bottom: 1rem;
    }
    /* Cleaner button styling */
    .stButton > button {
        border-radius: 0.5rem;
        font-weight: 500;
    }
    /* Walkthrough overlay */
    .walkthrough-overlay {
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background-color: rgba(0, 0, 0, 0.5);
        z-index: 999;
        pointer-events: none;
    }
    .walkthrough-highlight {
        position: relative;
        z-index: 1000;
        border: 3px solid #667eea;
        border-radius: 0.5rem;
        box-shadow: 0 0 20px rgba(102, 126, 234, 0.5);
        background-color: rgba(255, 255, 255, 0.95);
        padding: 1rem;
        margin: 0.5rem 0;
    }
    .walkthrough-tooltip {
        position: fixed;
        background: white;
        border: 2px solid #667eea;
        border-radius: 0.5rem;
        padding: 1rem;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        z-index: 1001;
        max-width: 400px;
    }
    </style>
    """, unsafe_allow_html=True)
