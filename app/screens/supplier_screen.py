"""
Operational Screen 3: Supplier Performance & Logistics Tracker
Continuous reliability scoring, lead time variance, reliability drift, and logistics lane performance.
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from analytics.supplier_analytics import compute_supplier_risk
from analytics.logistics_analytics import compute_logistics_metrics, compute_shipment_status_summary


def render():
    st.markdown('<div class="main-header">🚚 Supplier & Logistics Tracker</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Continuous vendor reliability scoring · lead time volatility · logistics lane bottleneck detection</div>', unsafe_allow_html=True)

    risk_df = compute_supplier_risk()
    logistics_df = compute_logistics_metrics()
    status_df = compute_shipment_status_summary()

    if risk_df.empty:
        st.warning("⚠️ No supplier data found. Please run the pipeline.")
        return

    declining_count = int((risk_df['trend'] == 'DECLINING').sum())
    top_risk_sup = risk_df.iloc[0]['supplier_id']
    avg_risk_score = risk_df['risk_index'].mean()
    high_risk_lanes = int((logistics_df['risk_level'] == 'HIGH_RISK').sum()) if not logistics_df.empty else 0

    # Top KPI Metrics
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Monitored Suppliers", len(risk_df))
    c2.metric("Declining Reliability", f"{declining_count} Vendors", delta=f"{declining_count} At Risk" if declining_count > 0 else "Stable", delta_color="inverse")
    c3.metric("Highest Risk Supplier", f"{top_risk_sup}", delta=f"Risk Score: {risk_df.iloc[0]['risk_index']:.1f}", delta_color="inverse")
    c4.metric("High-Risk Logistics Lanes", f"{high_risk_lanes} Lanes", delta="Bottlenecks", delta_color="inverse")

    st.markdown("---")

    # Tabs for Supplier & Logistics Deep Dive
    tab_sup, tab_log = st.tabs(["🏭 Supplier Performance Analysis", "🚛 Logistics Lane & Transit Performance"])

    with tab_sup:
        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("📊 Supplier Risk Index Ranking")
            fig_sup_bar = px.bar(
                risk_df.sort_values('risk_index', ascending=True),
                x='risk_index',
                y='supplier_id',
                orientation='h',
                color='trend',
                color_discrete_map={'DECLINING': '#EF4444', 'STABLE': '#10B981'},
                labels={'risk_index': 'Composite Risk Index (0-100)', 'supplier_id': 'Supplier', 'trend': 'Trend'},
                title="Composite Vendor Risk (Higher = Riskier)"
            )
            fig_sup_bar.update_layout(height=380, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig_sup_bar, use_container_width=True)

        with col2:
            st.subheader("🎯 On-Time Delivery vs Lead Time Variance")
            fig_scatter = px.scatter(
                risk_df,
                x='lead_time_variance',
                y='on_time_rate',
                size='risk_index',
                color='trend',
                hover_name='supplier_id',
                color_discrete_map={'DECLINING': '#EF4444', 'STABLE': '#10B981'},
                labels={'lead_time_variance': 'Lead Time Variance (Days σ)', 'on_time_rate': 'On-Time Fulfillment Rate'},
                title="Vendor Reliability Matrix (Bubble Size = Composite Risk)"
            )
            fig_scatter.update_layout(height=380, margin=dict(l=20, r=20, t=40, b=20))
            st.plotly_chart(fig_scatter, use_container_width=True)

        st.subheader("📋 Comprehensive Supplier Risk Table")
        st.dataframe(
            risk_df.style.format({
                'on_time_rate': '{:.1%}',
                'lead_time_variance': '{:.2f} d',
                'avg_reliability': '{:.3f}',
                'risk_index': '{:.1f}'
            }),
            use_container_width=True
        )

    with tab_log:
        if logistics_df.empty:
            st.info("Logistics telemetry being populated...")
        else:
            col_l1, col_l2 = st.columns([1, 1])
            with col_l1:
                st.subheader("🛣️ Average Delay by Logistics Corridor")
                fig_lane = px.bar(
                    logistics_df.sort_values('lane_risk_score', ascending=False),
                    x='lane_id',
                    y='avg_delay_days',
                    color='risk_level',
                    color_discrete_map={'HIGH_RISK': '#EF4444', 'MODERATE_RISK': '#F59E0B', 'LOW_RISK': '#10B981'},
                    labels={'avg_delay_days': 'Average Delay (Days)', 'lane_id': 'Corridor Lane'},
                    title="Logistics Transit Latency by Route"
                )
                fig_lane.update_layout(height=380, margin=dict(l=20, r=20, t=40, b=20))
                st.plotly_chart(fig_lane, use_container_width=True)

            with col_l2:
                st.subheader("📦 Network Shipment Status Distribution")
                if not status_df.empty:
                    fig_status = px.pie(
                        status_df,
                        names='status',
                        values='count',
                        hole=0.4,
                        title="Transit Status Across All Consignments",
                        color='status',
                        color_discrete_map={
                            'delivered': '#10B981',
                            'in_transit': '#3B82F6',
                            'delayed': '#EF4444',
                            'customs_hold': '#8B5CF6'
                        }
                    )
                    fig_status.update_layout(height=380, margin=dict(l=20, r=20, t=40, b=20))
                    st.plotly_chart(fig_status, use_container_width=True)

            st.subheader("📋 Logistics Corridor Performance Matrix")
            st.dataframe(
                logistics_df.style.format({
                    'avg_delay_days': '{:.1f} d',
                    'delay_rate_pct': '{:.1f}%',
                    'avg_distance_km': '{:.0f} km',
                    'lane_risk_score': '{:.1f}'
                }),
                use_container_width=True
            )