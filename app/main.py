"""
ChainPulse — Intelligent Supply Chain Management System
Capstone Project (Topic S4-I-03) · Impact pSiddhi 3.0
Main Streamlit Application with User Authentication & Live Data Ingestion
"""
import streamlit as st
import sys
import os

# Set page layout & metadata
st.set_page_config(
    page_title="ChainPulse | Intelligent SCM",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        font-size: 0.8rem;
        font-weight: 600;
        border-radius: 9999px;
        background-color: #ECFDF5;
        color: #059669;
        border: 1px solid #A7F3D0;
    }
</style>
""", unsafe_allow_html=True)

# Import backend storage & authentication
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from data.storage import get_event_count, init_db
from connectors.pipeline import run_pipeline
from app.auth import is_authenticated, render_login_page, render_user_sidebar

# Ensure DB initialized
init_db()

# Authentication Guard: Show Login Screen if not authenticated
if not is_authenticated():
    render_login_page()
    st.stop()

# --- Authenticated Application View ---

# Sidebar Setup
st.sidebar.image("https://img.icons8.com/fluency/96/supply-chain.png", width=64)
st.sidebar.title("📦 ChainPulse")
st.sidebar.caption("Intelligent Supply Chain Management")

# Render User Profile Card & Logout Button
render_user_sidebar()

# System Status indicator
st.sidebar.markdown(
    '<span class="status-badge">🟢 System Online · Free Tier F1</span>',
    unsafe_allow_html=True
)

st.sidebar.divider()

# Navigation Menu (5 Operational Screens)
page = st.sidebar.radio(
    "Navigation Menu",
    [
        "📈 Demand Signal Dashboard",
        "📦 Inventory Position Board",
        "🚚 Supplier & Logistics Tracker",
        "🤖 AI Insight Hub & Copilot",
        "📥 Live Data Ingestion & Entry"
    ]
)

st.sidebar.divider()

# Live Data Telemetry
event_counts = get_event_count()
total_events = sum(event_counts.values()) if event_counts else 0

st.sidebar.subheader("📊 Ingested Telemetry")
st.sidebar.text(f"• ERP Demand: {event_counts.get('erp', 0):,} events")
st.sidebar.text(f"• Supplier Feeds: {event_counts.get('supplier', 0):,} events")
st.sidebar.text(f"• Logistics API: {event_counts.get('logistics', 0):,} events")
st.sidebar.caption(f"Total Canonical Events: **{total_events:,}**")

if st.sidebar.button("🔄 Re-run Data Ingestion Pipeline", use_container_width=True):
    with st.sidebar.status("Ingesting 3 domains..."):
        run_pipeline(days=90)
    st.sidebar.success("Pipeline refreshed successfully!")
    st.rerun()

st.sidebar.divider()
st.sidebar.caption("🎓 **Impact pSiddhi 3.0** · S4-I-03 Capstone\nCandidate: **Naveenkumar Mohankumar** (P441)")

# Page Router
if page == "📈 Demand Signal Dashboard":
    import screens.demand_screen as screen
    screen.render()
elif page == "📦 Inventory Position Board":
    import screens.inventory_screen as screen
    screen.render()
elif page == "🚚 Supplier & Logistics Tracker":
    import screens.supplier_screen as screen
    screen.render()
elif page == "🤖 AI Insight Hub & Copilot":
    import screens.insight_screen as screen
    screen.render()
elif page == "📥 Live Data Ingestion & Entry":
    import screens.ingestion_screen as screen
    screen.render()