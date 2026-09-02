"""
Operational Screen 4: AI Insight Hub
Consolidated AI optimization engine covering 3 scenarios:
1. Demand Surge & Spike Forecast
2. Inventory Risk & Replenishment Directives
3. Supplier Reliability Drift & Disruption Mitigation
"""
import streamlit as st
import json
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from ai.demand_ai import generate_demand_narrative
from ai.inventory_ai import generate_inventory_recommendations
from ai.supplier_ai import generate_supplier_narrative


def render():
    st.markdown('<div class="main-header">🤖 AI Insight Hub</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Multi-domain AI synthesis · prescriptive mitigation recommendations · Gemini 2.5 Flash inference</div>', unsafe_allow_html=True)

    # Top Control Bar
    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        if st.button("🔄 Generate Fresh AI Optimization", type="primary", use_container_width=True):
            st.session_state.pop('insights', None)
            st.rerun()

    with col_info:
        st.caption("⚡ Powered by **Google AI Studio — Gemini 2.5 Flash (Free Tier)** with local fallback engine.")

    # Lazy-load / cached AI insights
    if 'insights' not in st.session_state:
        with st.spinner("Analyzing multi-domain telemetry across ERP, Suppliers, and Logistics..."):
            st.session_state['insights'] = {
                'demand': generate_demand_narrative(),
                'inventory': generate_inventory_recommendations(),
                'supplier': generate_supplier_narrative()
            }

    insights = st.session_state['insights']
    demand_res = insights['demand']
    inv_res = insights['inventory']
    sup_res = insights['supplier']

    # AI Summary Metrics
    m1, m2, m3 = st.columns(3)
    m1.metric("Demand Spikes Identified", f"{demand_res.get('spike_count', 0)} SKUs", delta="Spike Scenario", delta_color="inverse")
    m2.metric("Inventory Positions at Risk", f"{inv_res.get('at_risk_count', 0)} SKUs", delta="Stockout Scenario", delta_color="inverse")
    m3.metric("Suppliers with Declining Trend", f"{sup_res.get('declining_count', 0)} Vendors", delta="Disruption Scenario", delta_color="inverse")

    st.markdown("---")

    # Scenario Cards Layout
    tab1, tab2, tab3 = st.tabs([
        "📈 Scenario 1: Demand Spike Optimization",
        "📦 Scenario 2: Inventory Risk & Replenishment",
        "🚚 Scenario 3: Supplier Reliability & Lane Mitigation"
    ])

    with tab1:
        st.subheader("📈 AI Demand Spike Forecast & Procurement Alert")
        st.info(demand_res.get('narrative', 'No narrative generated.'))
        
        st.markdown("**Top Movers Supporting Telemetry:**")
        if 'supporting_data' in demand_res and demand_res['supporting_data']:
            st.dataframe(demand_res['supporting_data'], use_container_width=True)

    with tab2:
        st.subheader("📦 AI Inventory Reorder Directives & Risk Assessment")
        st.warning(inv_res.get('narrative', 'No narrative generated.'))
        
        st.markdown("**At-Risk Inventory Positions Data:**")
        if 'supporting_data' in inv_res and inv_res['supporting_data']:
            st.dataframe(inv_res['supporting_data'], use_container_width=True)

    with tab3:
        st.subheader("🚚 AI Supplier Disruption Mitigation Plan")
        st.error(sup_res.get('narrative', 'No narrative generated.'))
        
        st.markdown("**High-Risk Supplier Telemetry:**")
        if 'supporting_data' in sup_res and sup_res['supporting_data']:
            st.dataframe(sup_res['supporting_data'], use_container_width=True)

    st.markdown("---")

    # Report Export Actions
    st.subheader("📥 Export AI Optimization Intelligence")
    col_exp1, col_exp2 = st.columns(2)

    export_text = f"""===================================================================
CHAINPULSE AI OPTIMIZATION REPORT (Gemini 2.5 Flash Free Tier)
Project: S4-I-03 Capstone · Candidate: Naveenkumar Mohankumar (P441)
===================================================================

[SCENARIO 1: DEMAND SPIKE FORECAST]
{demand_res.get('narrative')}

[SCENARIO 2: INVENTORY RISK & REPLENISHMENT DIRECTIVES]
{inv_res.get('narrative')}

[SCENARIO 3: SUPPLIER RELIABILITY & MITIGATION]
{sup_res.get('narrative')}

===================================================================
Generated autonomously via ChainPulse SCM Analytics & AI Engine.
"""

    with col_exp1:
        st.download_button(
            label="📄 Download Operations Executive Brief (.txt)",
            data=export_text,
            file_name="chainpulse_executive_brief.txt",
            mime="text/plain",
            use_container_width=True
        )

    with col_exp2:
        st.download_button(
            label="📊 Download Structured JSON Telemetry (.json)",
            data=json.dumps(insights, indent=2),
            file_name="chainpulse_ai_insights.json",
            mime="application/json",
            use_container_width=True
        )