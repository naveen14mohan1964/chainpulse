"""
Operational Screen 2: Multi-Echelon Inventory Optimization (MEIO)
Dynamic safety stock with variable service levels (90%-99%),
ABC/XYZ matrix segmentation, and Economic Order Quantity (EOQ) sizing.
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from analytics.inventory_analytics import compute_inventory_positions, SERVICE_LEVEL_Z


def render():
    st.markdown('<div class="main-header">📦 Multi-Echelon Inventory Optimization (MEIO)</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Dynamic safety stock · ABC/XYZ portfolio matrix · EOQ batch sizing · service level SLA tuning</div>', unsafe_allow_html=True)

    # Multi-Echelon Service Level Tuning Selector
    col_sl1, col_sl2 = st.columns([1, 2])
    with col_sl1:
        service_level = st.selectbox(
            "🎯 Cycle Service Level Target (SLA):",
            ["90%", "95%", "98%", "99%"],
            index=1,
            help="Higher service levels increase safety stock buffers (Z-factor) to prevent stockouts."
        )
    with col_sl2:
        z_val = SERVICE_LEVEL_Z.get(service_level, 1.65)
        st.info(f"⚙️ **Active Statistical Parameters**: Service Level = **{service_level}** | Factor **$Z = {z_val}$** | Average Lead Time = **7 Days**")

    positions = compute_inventory_positions(service_level=service_level)

    if positions.empty:
        st.warning("⚠️ No inventory data found. Please run the pipeline.")
        return

    healthy_count = int((positions['risk_status'] == 'HEALTHY').sum())
    stockout_count = int((positions['risk_status'] == 'STOCKOUT_RISK').sum())
    overstock_count = int((positions['risk_status'] == 'OVERSTOCK_RISK').sum())
    total_val = positions['total_stock_value'].sum() if 'total_stock_value' in positions.columns else 0.0

    # Top KPI Metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Healthy Buffer SKUs", f"{healthy_count} / {len(positions)}", delta=f"{(healthy_count/len(positions))*100:.0f}% SLA Compliant")
    c2.metric("Critical Stockouts", f"{stockout_count} SKUs", delta=f"{stockout_count} Replenish Now" if stockout_count > 0 else "Safe", delta_color="inverse")
    c3.metric("Overstock Exposure", f"{overstock_count} SKUs", delta="Tied Working Capital", delta_color="off")
    c4.metric("Total Warehouse Capital", f"₹{total_val:,.0f}")

    st.markdown("---")

    # Tabs for MEIO & ABC/XYZ
    tab_overview, tab_abcxyz, tab_calc = st.tabs([
        "📊 Stock vs Reorder Points",
        "🎯 ABC / XYZ Portfolio Matrix",
        "🧮 Replenishment & EOQ Calculator"
    ])

    with tab_overview:
        col_left, col_right = st.columns([1, 1])

        with col_left:
            st.subheader("🍩 Portfolio Risk Status")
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
                title=f"Inventory Health Breakdown (at {service_level} Service Level)"
            )
            fig_pie.update_layout(height=380, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig_pie, use_container_width=True)

        with col_right:
            st.subheader("📊 Stock Level vs. Reorder Point (ROP)")
            sorted_pos = positions.sort_values('current_stock')
            fig_bar = go.Figure()
            fig_bar.add_trace(go.Bar(x=sorted_pos['sku'], y=sorted_pos['current_stock'], name='Current On-Hand', marker_color='#3B82F6'))
            fig_bar.add_trace(go.Bar(x=sorted_pos['sku'], y=sorted_pos['reorder_point'], name='Statistical ROP', marker_color='#F97316'))
            fig_bar.update_layout(
                barmode='group',
                height=380,
                xaxis_title="SKU",
                yaxis_title="Units",
                margin=dict(l=20, r=20, t=40, b=20),
                title="On-Hand Units vs Replenishment Triggers"
            )
            st.plotly_chart(fig_bar, use_container_width=True)

    with tab_abcxyz:
        st.subheader("🎯 ABC/XYZ Strategic Inventory Classification")
        st.markdown("""
        * **ABC (Value Tier):** **A** = Top 80% capital volume, **B** = Next 15%, **C** = Bottom 5%.
        * **XYZ (Predictability):** **X** = Stable demand ($CV < 0.25$), **Y** = Moderate volatility ($0.25 \le CV < 0.50$), **Z** = Highly volatile demand ($CV \ge 0.50$).
        """)

        if 'segment' in positions.columns:
            seg_counts = positions['segment'].value_counts().reset_index()
            seg_counts.columns = ['Segment', 'SKU Count']
            
            col_abc1, col_abc2 = st.columns([1, 1])
            with col_abc1:
                fig_seg = px.bar(
                    seg_counts,
                    x='Segment',
                    y='SKU Count',
                    color='Segment',
                    title="SKU Distribution across ABC/XYZ Segments"
                )
                st.plotly_chart(fig_seg, use_container_width=True)

            with col_abc2:
                fig_scat = px.scatter(
                    positions,
                    x='cv',
                    y='annual_consumption_value',
                    color='risk_status',
                    size='total_stock_value',
                    hover_name='sku',
                    labels={'cv': 'Demand Volatility (Coefficient of Variation)', 'annual_consumption_value': 'Annual Revenue Volume (₹)'},
                    title="Portfolio Risk Matrix (Bubble Size = Tied Capital)"
                )
                st.plotly_chart(fig_scat, use_container_width=True)

    with tab_calc:
        st.subheader("🧮 Interactive Replenishment & EOQ Calculator")
        selected_sku = st.selectbox("Select SKU for replenishment assessment:", positions['sku'].tolist())
        sku_data = positions[positions['sku'] == selected_sku].iloc[0]

        sc1, sc2, sc3, sc4 = st.columns(4)
        sc1.metric("Current Stock", f"{sku_data['current_stock']} units")
        sc2.metric("Reorder Point", f"{sku_data['reorder_point']} units")
        sc3.metric("Safety Stock Buffer", f"{sku_data['safety_stock']} units")
        sc4.metric("Calculated EOQ Batch", f"{sku_data['eoq']} units", help="Economic Order Quantity minimizing ordering and holding costs")

        deficit = max(0.0, sku_data['reorder_point'] - sku_data['current_stock'])
        if deficit > 0:
            st.error(f"🚨 **Recommendation**: Immediate purchase order required for **{selected_sku}** (Segment: **{sku_data.get('segment', 'AX')}**). Suggested Order Quantity: **{int(max(sku_data['eoq'], deficit + sku_data['safety_stock'])):,} units**.")
        elif sku_data['risk_status'] == 'OVERSTOCK_RISK':
            st.warning(f"⚠️ **Notice**: **{selected_sku}** is overstocked. Working capital exposure: **₹{sku_data.get('total_stock_value', 0):,.2f}**.")
        else:
            st.success(f"✅ **Healthy Buffer**: **{selected_sku}** has adequate inventory coverage.")

    # Comprehensive Table
    st.markdown("---")
    st.subheader("📋 Comprehensive SKU Inventory Positions & Strategy Matrix")

    def highlight_risk_row(row):
        if row['risk_status'] == 'STOCKOUT_RISK':
            return ['background-color: #FEE2E2; color: #991B1B'] * len(row)
        elif row['risk_status'] == 'OVERSTOCK_RISK':
            return ['background-color: #FEF3C7; color: #92400E'] * len(row)
        return ['background-color: #ECFDF5; color: #065F46'] * len(row)

    st.dataframe(
        positions.style.format({
            'unit_cost': '₹{:,.2f}',
            'total_stock_value': '₹{:,.2f}',
            'annual_consumption_value': '₹{:,.2f}',
            'cv': '{:.2f}'
        }).apply(highlight_risk_row, axis=1),
        use_container_width=True
    )