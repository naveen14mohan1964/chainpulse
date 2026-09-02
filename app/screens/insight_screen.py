"""
Operational Screen 4: AI Insight Hub & Interactive Copilot
Consolidated AI optimization engine covering:
1. Demand Surge & Spike Forecast
2. Inventory Risk & Replenishment Directives
3. Supplier Reliability Drift & Disruption Mitigation
4. Interactive What-If Stress Testing Playground
5. Conversational Supply Chain AI Copilot (Gemini 2.5 Flash)
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import json
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from ai.demand_ai import generate_demand_narrative
from ai.inventory_ai import generate_inventory_recommendations
from ai.supplier_ai import generate_supplier_narrative
from ai.gemini_client import generate
from analytics.demand_analytics import compute_demand_trends
from analytics.inventory_analytics import compute_inventory_positions
from analytics.supplier_analytics import compute_supplier_risk
from analytics.logistics_analytics import compute_logistics_metrics


def render():
    st.markdown('<div class="main-header">🤖 AI Insight Hub & Strategic Copilot</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Multi-domain AI synthesis · prescriptive mitigation directives · interactive what-if simulation · conversational Copilot</div>', unsafe_allow_html=True)

    # Top Control Bar
    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        if st.button("🔄 Generate Fresh AI Optimization", type="primary", use_container_width=True):
            st.session_state.pop('insights', None)
            st.rerun()

    with col_info:
        st.caption("⚡ Powered by **Google AI Studio — Gemini 2.5 Flash (Free Tier)** with deterministic local fallback engine.")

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
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Demand Spikes Identified", f"{demand_res.get('spike_count', 0)} SKUs", delta="Spike Scenario", delta_color="inverse")
    m2.metric("Inventory Positions at Risk", f"{inv_res.get('at_risk_count', 0)} SKUs", delta="Stockout Scenario", delta_color="inverse")
    m3.metric("Suppliers with Declining Trend", f"{sup_res.get('declining_count', 0)} Vendors", delta="Disruption Scenario", delta_color="inverse")
    m4.metric("AI Model Active", "Gemini 2.5 Flash", delta="Free Tier F1")

    st.markdown("---")

    # Main Navigation Tabs: 3 Scenarios + What-If Simulator + Copilot
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Scenario 1: Demand Spike",
        "📦 Scenario 2: Inventory Reorder",
        "🚚 Scenario 3: Supplier Mitigation",
        "🧪 What-If Stress Testing Simulator",
        "💬 Interactive Supply Chain AI Copilot"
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

    with tab4:
        st.subheader("🧪 What-If Supply Chain Stress Testing Simulation")
        st.caption("Simulate real-world disruptions (e.g. demand surges, vendor delays) to evaluate system-wide ripple effects.")

        sim_c1, sim_c2 = st.columns(2)
        with sim_c1:
            demand_shock_pct = st.slider("⚡ Injected Demand Surge (%)", min_value=0, max_value=200, value=50, step=10, help="Simulate a sudden network-wide surge in consumption")
        with sim_c2:
            lead_time_shock_days = st.slider("⏳ Injected Supplier Lead Time Delay (Days)", min_value=0, max_value=14, value=4, step=1, help="Simulate freight lane bottlenecks & vendor delays")

        # Compute dynamic simulated impact
        pos = compute_inventory_positions()
        if not pos.empty:
            simulated_pos = pos.copy()
            # Calculate adjusted Safety Stock & ROP under shock conditions
            simulated_pos['simulated_rop'] = simulated_pos['reorder_point'] * (1 + demand_shock_pct/100.0) + (lead_time_shock_days * 15.0)
            simulated_pos['simulated_risk'] = simulated_pos.apply(
                lambda r: 'CRITICAL_STOCKOUT' if r['current_stock'] < r['simulated_rop'] * 0.7 else ('HEALTHY' if r['current_stock'] >= r['simulated_rop'] else 'VULNERABLE'),
                axis=1
            )

            stockouts_under_shock = (simulated_pos['simulated_risk'] == 'CRITICAL_STOCKOUT').sum()
            
            sc1, sc2, sc3 = st.columns(3)
            sc1.metric("Current Stockouts", int((pos['risk_status'] == 'STOCKOUT_RISK').sum()))
            sc2.metric("Simulated Stockouts Under Shock", int(stockouts_under_shock), delta=f"+{int(stockouts_under_shock - (pos['risk_status'] == 'STOCKOUT_RISK').sum())} New Stockouts", delta_color="inverse")
            sc3.metric("Required Safety Stock Expansion", f"+{(demand_shock_pct * 0.6 + lead_time_shock_days * 8):.0f}%")

            fig_sim = go.Figure()
            fig_sim.add_trace(go.Bar(x=simulated_pos['sku'], y=simulated_pos['current_stock'], name='Current Stock', marker_color='#3B82F6'))
            fig_sim.add_trace(go.Bar(x=simulated_pos['sku'], y=simulated_pos['simulated_rop'], name='Simulated Shock ROP', marker_color='#EF4444'))
            fig_sim.update_layout(barmode='group', title=f"Impact Analysis: Stock vs Shock Reorder Points (+{demand_shock_pct}% Demand, +{lead_time_shock_days}d Lead Time)", height=380)
            st.plotly_chart(fig_sim, use_container_width=True)

    with tab5:
        st.subheader("💬 Interactive Supply Chain AI Copilot")
        st.caption("Ask free-form questions to Gemini 2.5 Flash grounded in live SQLite multi-domain telemetry.")

        quick_queries = [
            "Which 3 suppliers pose the greatest disruption risk and why?",
            "What immediate procurement orders should we trigger today?",
            "How can we optimize our safety stock buffers to minimize tied working capital?",
            "Which logistics transit corridors have the highest delay accumulation?"
        ]
        
        selected_q = st.selectbox("💡 Choose a Quick Operational Prompt (or type below):", ["-- Custom Prompt --"] + quick_queries)
        
        user_prompt = st.text_input("Enter your operational question to the AI Copilot:", value="" if selected_q == "-- Custom Prompt --" else selected_q)
        
        if st.button("🚀 Ask Gemini Copilot", use_container_width=True):
            if user_prompt.strip():
                with st.spinner("Gemini 2.5 Flash is analyzing live multi-domain telemetry..."):
                    # Grounding context from live analytics
                    sup_data = compute_supplier_risk().head(3).to_dict('records')
                    inv_data = compute_inventory_positions().head(5).to_dict('records')
                    log_data = compute_logistics_metrics().head(3).to_dict('records')

                    grounded_context = f"""You are ChainPulse AI Copilot, an expert supply chain analytics assistant.
Live Telemetry Snapshot:
Top Risk Suppliers: {sup_data}
Inventory Positions: {inv_data}
Logistics Corridors: {log_data}

User Question: {user_prompt}

Provide a crisp, professional, domain-grounded response (max 150 words) with specific SKU/Supplier IDs and prescriptive action points."""

                    copilot_response = generate(grounded_context)
                    st.success("🤖 **Copilot Analysis:**")
                    st.markdown(copilot_response)
            else:
                st.warning("Please enter a question.")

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