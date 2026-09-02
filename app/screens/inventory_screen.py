"""
Operational Screen 2: Inventory Position Board
Statistical safety stock, dynamic reorder points, and automated stockout/overstock risk classification.
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from analytics.inventory_analytics import compute_inventory_positions


def render():
    st.markdown('<div class="main-header">📦 Inventory Position Board</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Dynamic safety stock · statistical reorder points · stockout & overstock risk detection</div>', unsafe_allow_html=True)

    positions = compute_inventory_positions()

    if positions.empty:
        st.warning("⚠️ No inventory data found. Please run the pipeline.")
        return

    healthy_count = int((positions['risk_status'] == 'HEALTHY').sum())
    stockout_count = int((positions['risk_status'] == 'STOCKOUT_RISK').sum())
    overstock_count = int((positions['risk_status'] == 'OVERSTOCK_RISK').sum())
    total_skus = len(positions)

    # Top KPI Metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Healthy Positions", f"{healthy_count} / {total_skus}", delta=f"{(healthy_count/total_skus)*100:.0f}% Compliant")
    c2.metric("Stockout Risk", f"{stockout_count} SKUs", delta=f"{stockout_count} Immediate Action" if stockout_count > 0 else "Safe", delta_color="inverse")
    c3.metric("Overstock Risk", f"{overstock_count} SKUs", delta="Tied Capital" if overstock_count > 0 else "Optimal", delta_color="off")
    c4.metric("Avg Safety Stock Target", f"{positions['safety_stock'].mean():.0f} units", help="Derived via Z=1.65 (95% Service Level) * StdDev * sqrt(LeadTime)")

    st.markdown("---")

    # Visualizations Row
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("🍩 Inventory Risk Breakdown")
        fig_pie = px.pie(
            positions,
            names='risk_status',
            color='risk_status',
            hole=0.45,
            color_discrete_map={
                'HEALTHY': '#10B981',
                'STOCKOUT_RISK': '#EF4444',
                'OVERSTOCK_RISK': '#F59E0B'
            },
            title="Portfolio Risk Status Distribution"
        )
        fig_pie.update_layout(height=380, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_right:
        st.subheader("📊 Stock Level vs. Reorder Point")
        sorted_pos = positions.sort_values('current_stock')
        fig_bar = go.Figure()
        fig_bar.add_trace(go.Bar(x=sorted_pos['sku'], y=sorted_pos['current_stock'], name='Current On-Hand Stock', marker_color='#3B82F6'))
        fig_bar.add_trace(go.Bar(x=sorted_pos['sku'], y=sorted_pos['reorder_point'], name='Statistical Reorder Point', marker_color='#F97316'))
        fig_bar.update_layout(
            barmode='group',
            height=380,
            xaxis_title="SKU",
            yaxis_title="Units",
            margin=dict(l=20, r=20, t=40, b=20),
            title="Comparison: On-Hand Inventory vs Reorder Trigger"
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # Statistical Formula Reference & Reorder Scenario
    st.markdown("---")
    with st.expander("📐 Statistical Replenishment Model Parameters & Formula Details", expanded=False):
        st.latex(r"\text{Safety Stock (SS)} = Z_{0.95} \times \sigma_{\text{demand}} \times \sqrt{L_{\text{avg}}}")
        st.latex(r"\text{Reorder Point (ROP)} = (\mu_{\text{daily demand}} \times L_{\text{avg}}) + \text{Safety Stock}")
        st.caption("Where $Z = 1.65$ represents a 95% service level cycle target, and default supplier lead time $L_{\text{avg}} = 7$ days.")

    # Interactive Replenishment Calculator
    st.subheader("🧮 Interactive Replenishment Guidance Simulator")
    selected_sku = st.selectbox("Select SKU for replenishment assessment:", positions['sku'].tolist())
    sku_data = positions[positions['sku'] == selected_sku].iloc[0]

    sc1, sc2, sc3, sc4 = st.columns(4)
    sc1.metric("Current Stock", f"{sku_data['current_stock']} units")
    sc2.metric("Reorder Point", f"{sku_data['reorder_point']} units")
    sc3.metric("Safety Stock Buffer", f"{sku_data['safety_stock']} units")
    sc4.metric("Status", sku_data['risk_status'])

    deficit = max(0.0, sku_data['reorder_point'] - sku_data['current_stock'])
    if deficit > 0:
        st.error(f"🚨 **Recommendation**: Immediate purchase order required for **{selected_sku}**. Recommended minimum replenishment quantity: **{int(deficit + sku_data['safety_stock']):,} units**.")
    elif sku_data['risk_status'] == 'OVERSTOCK_RISK':
        st.warning(f"⚠️ **Notice**: **{selected_sku}** is overstocked (Stock > 2.5x ROP). Pause pending procurement batches.")
    else:
        st.success(f"✅ **Healthy Buffer**: **{selected_sku}** has adequate inventory coverage.")

    # Full Data Table
    st.markdown("---")
    st.subheader("📋 SKU Inventory Positions & Risk Matrix")

    def highlight_risk_row(row):
        if row['risk_status'] == 'STOCKOUT_RISK':
            return ['background-color: #FEE2E2; color: #991B1B'] * len(row)
        elif row['risk_status'] == 'OVERSTOCK_RISK':
            return ['background-color: #FEF3C7; color: #92400E'] * len(row)
        return ['background-color: #ECFDF5; color: #065F46'] * len(row)

    st.dataframe(positions.style.apply(highlight_risk_row, axis=1), use_container_width=True)