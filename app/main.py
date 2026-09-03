"""
ChainPulse — Enterprise Intelligent Supply Chain Operating System
Impact pSiddhi 3.0 Capstone (Topic S4-I-03)
7-Module Enterprise Navigation & Command Center
"""
import streamlit as st
import sys
import os

# Set page layout & metadata
st.set_page_config(
    page_title="ChainPulse Enterprise SCM",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Enterprise CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.1rem;
        font-weight: 800;
        color: #0F172A;
        margin-bottom: 0.1rem;
        letter-spacing: -0.02em;
    }
    .sub-header {
        font-size: 0.95rem;
        color: #64748B;
        margin-bottom: 1.2rem;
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
    .stMetric {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 0.75rem !important;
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
st.sidebar.title("📦 ChainPulse SCM")
st.sidebar.caption("Enterprise Supply Chain Operating System")

# Render User Profile Card & Logout Button
render_user_sidebar()

# System Status indicator
st.sidebar.markdown(
    '<span class="status-badge">🟢 Enterprise Cloud Live · Azure F1</span>',
    unsafe_allow_html=True
)

st.sidebar.divider()

# Navigation Menu (7 Enterprise Modules)
page = st.sidebar.radio(
    "Enterprise Navigation Menu",
    [
        "🏢 Executive Control Tower",
        "📈 Demand Planning Studio",
        "📦 Multi-Echelon Inventory (MEIO)",
        "🚚 Supplier & Logistics Radar",
        "⚡ Automated Procurement & PO Hub",
        "🤖 Cognitive AI Copilot & Simulator",
        "📥 Data Integration & Power BI Hub"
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
if page == "🏢 Executive Control Tower":
    import screens.control_tower_screen as screen
    screen.render()
elif page == "📈 Demand Planning Studio":
    import screens.demand_screen as screen
    screen.render()
elif page == "📦 Multi-Echelon Inventory (MEIO)":
    import screens.inventory_screen as screen
    screen.render()
elif page == "🚚 Supplier & Logistics Radar":
    import screens.supplier_screen as screen
    screen.render()
elif page == "⚡ Automated Procurement & PO Hub":
    import screens.procurement_screen as screen
    screen.render()
elif page == "🤖 Cognitive AI Copilot & Simulator":
    import screens.insight_screen as screen
    screen.render()
elif page == "📥 Data Integration & Power BI Hub":
    import screens.ingestion_screen as screen
    screen.render()