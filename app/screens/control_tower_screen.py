"""
Operational Screen 1: Executive Control Tower & Global SCM Radar
Provides end-to-end operational visibility, enterprise health scoring,
On-Time In-Full (OTIF) rates, working capital risk exposure, and real-time alert triage.
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from analytics.demand_analytics import compute_demand_trends
from analytics.inventory_analytics import compute_inventory_positions
from analytics.supplier_analytics import compute_supplier_risk
from analytics.logistics_analytics import compute_logistics_metrics


def render():
    st.markdown('<div class="main-header">🏢 Executive SCM Control Tower</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Global enterprise command center · On-Time In-Full (OTIF) telemetry · working capital risk · multi-node disruption radar</div>', unsafe_allow_html=True)

    # Fetch enterprise models
    demand_df = compute_demand_trends()
    inv_df = compute_inventory_positions()
    sup_df = compute_supplier_risk()
    log_df = compute_logistics_metrics()

    if inv_df.empty or sup_df.empty:
        st.warning("⚠️ Telemetry loading. Please initialize the pipeline.")
        return

    # Executive Calculations
    total_capital_tied = inv_df['total_stock_value'].sum() if 'total_stock_value' in inv_df.columns else 0.0
    stockouts_count = int((inv_df['risk_status'] == 'STOCKOUT_RISK').sum())
    overstock_count = int((inv_df['risk_status'] == 'OVERSTOCK_RISK').sum())
    demand_spikes = int(demand_df['is_demand_spike'].sum()) if not demand_df.empty else 0
    avg_otd = sup_df['on_time_rate'].mean() if not sup_df.empty else 0.95
    declining_sups = int((sup_df['trend'] == 'DECLINING').sum()) if not sup_df.empty else 0

    # Composite Network Health Score (0-100)
    health_score = round(max(0.0, min(100.0, (avg_otd * 50.0) + (1.0 - (stockouts_count / len(inv_df))) * 30.0 + (1.0 - (declining_sups / len(sup_df))) * 20.0)), 1)

    # Top Executive KPI Ribbon
    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Network Health Score",
        f"{health_score} / 100",
        delta="Optimal Operating State" if health_score >= 80 else "Attention Required",
        delta_color="normal" if health_score >= 80 else "inverse"
    )
    c2.metric(
        "Network OTIF Rate",
        f"{avg_otd:.1%}",
        delta=f"Target: 95.0% | {'✅ Met' if avg_otd >= 0.95 else '⚠️ Under Target'}",
        delta_color="normal" if avg_otd >= 0.95 else "inverse"
    )
    c3.metric(
        "Total Inventory Capital",
        f"₹{total_capital_tied:,.0f}",
        help="Aggregated monetary value of current on-hand warehouse inventory across all SKUs"
    )
    c4.metric(
        "Active Disruption Radar",
        f"{stockouts_count + demand_spikes + declining_sups} Critical Flags",
        delta=f"{stockouts_count} Stockouts · {demand_spikes} Spikes · {declining_sups} Vendor Risks",
        delta_color="inverse"
    )

    st.markdown("---")

    # Executive Overview Visualizations
    col_l, col_r = st.columns([1, 1])

    with col_l:
        st.subheader("🌐 Multi-Domain Risk Distribution Radar")
        categories = ['On-Time Delivery', 'Inventory Health', 'Demand Stability', 'Supplier Reliability', 'Logistics Throughput']
        
        # Calculate normalized domain scores (0-100)
        inv_score = ((len(inv_df) - stockouts_count) / len(inv_df)) * 100 if len(inv_df) > 0 else 80
        demand_score = ((len(demand_df) - demand_spikes) / len(demand_df)) * 100 if len(demand_df) > 0 else 85
        sup_score = ((len(sup_df) - declining_sups) / len(sup_df)) * 100 if len(sup_df) > 0 else 80
        log_score = (100 - log_df['lane_risk_score'].mean()) if not log_df.empty else 85
        otd_score = avg_otd * 100

        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=[otd_score, inv_score, demand_score, sup_score, log_score],
            theta=categories,
            fill='toself',
            name='Current Network Performance',
            line_color='#2563EB',
            fillcolor='rgba(37, 99, 235, 0.25)'
        ))
        fig_radar.add_trace(go.Scatterpolar(
            r=[95, 90, 90, 90, 90],
            theta=categories,
            name='Target SLA Threshold',
            line=dict(color='#10B981', dash='dash')
        ))
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            showlegend=True,
            height=380,
            margin=dict(l=30, r=30, t=30, b=30)
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    with col_r:
        st.subheader("💰 Portfolio Value by ABC Classification")
        if 'abc_class' in inv_df.columns:
            abc_summary = inv_df.groupby('abc_class')['total_stock_value'].sum().reset_index()
            fig_abc = px.pie(
                abc_summary,
                names='abc_class',
                values='total_stock_value',
                hole=0.45,
                color='abc_class',
                color_discrete_map={'A': '#EF4444', 'B': '#F59E0B', 'C': '#3B82F6'},
                title="Capital Tied in Inventory by Value Tier"
            )
            fig_abc.update_layout(height=380, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig_abc, use_container_width=True)
        else:
            st.info("ABC Portfolio data processing...")

    # Real-time Critical Alerts & Triage Feed
    st.markdown("---")
    st.subheader("🚨 Real-Time Disruption Triage & Exception Queue")

    t1, t2, t3 = st.columns(3)
    with t1:
        st.markdown("**📉 Critical Stockout Risks (Action Required):**")
        stockouts_df = inv_df[inv_df['risk_status'] == 'STOCKOUT_RISK']
        if not stockouts_df.empty:
            for _, r in stockouts_df.head(4).iterrows():
                st.error(f"🔴 **{r['sku']}** (Class {r.get('abc_class', 'A')}): On-Hand: **{r['current_stock']}** vs ROP: **{r['reorder_point']}** (Deficit: {int(r['reorder_point'] - r['current_stock'])} units)")
        else:
            st.success("✅ All SKU buffers healthy.")

    with t2:
        st.markdown("**⚡ Sudden Demand Surges (>1.8σ):**")
        spikes_df = demand_df[demand_df['is_demand_spike'] == True]
        if not spikes_df.empty:
            for _, r in spikes_df.head(4).iterrows():
                st.warning(f"⚡ **{r['sku']}**: Surge **{r['wow_change_pct']:+.1f}%** WoW (Recent: {r['recent_avg_demand']:.0f} u/day)")
        else:
            st.success("✅ No unhandled demand surges.")

    with t3:
        st.markdown("**⚠️ Declining Vendor Reliability:**")
        declining_df = sup_df[sup_df['trend'] == 'DECLINING']
        if not declining_df.empty:
            for _, r in declining_df.head(4).iterrows():
                st.error(f"🚚 **{r['supplier_id']}**: Risk Index **{r['risk_index']:.1f}** | OTD: **{r['on_time_rate']:.1%}**")
        else:
            st.success("✅ All vendor baselines stable.")
