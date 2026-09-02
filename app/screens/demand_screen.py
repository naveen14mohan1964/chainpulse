"""
Operational Screen 1: Demand Signal Dashboard
Live demand trends, statistical spike identification, and historical time-series analytics.
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from analytics.demand_analytics import compute_demand_trends, load_erp_dataframe


def render():
    st.markdown('<div class="main-header">📈 Demand Signal Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Continuous consumption telemetry · statistical spike alerts · moving average trends</div>', unsafe_allow_html=True)

    trends = compute_demand_trends()
    df = load_erp_dataframe()

    if trends.empty or df.empty:
        st.warning("⚠️ No demand data found. Please run the data ingestion pipeline from the sidebar.")
        return

    # Top KPI Metrics
    spikes_count = int(trends['is_demand_spike'].sum())
    max_wow = trends['wow_change_pct'].max()
    max_sku = trends.loc[trends['wow_change_pct'].idxmax()]['sku']
    avg_wow = trends['wow_change_pct'].mean()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("SKUs Monitored", len(trends), help="Total active SKUs in ERP master dataset")
    c2.metric("Spikes Detected", f"{spikes_count} SKUs", delta=f"{spikes_count} Critical" if spikes_count > 0 else "Normal", delta_color="inverse")
    c3.metric("Highest WoW Surge", f"+{max_wow:.1f}%", delta=f"SKU: {max_sku}")
    c4.metric("Network Avg WoW Change", f"{avg_wow:.1f}%")

    st.markdown("---")

    # Visualizations Row 1
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("📊 Week-over-Week Demand Growth (%)")
        sorted_trends = trends.sort_values('wow_change_pct', ascending=False)
        fig_bar = px.bar(
            sorted_trends,
            x='sku',
            y='wow_change_pct',
            color='is_demand_spike',
            color_discrete_map={True: '#EF4444', False: '#3B82F6'},
            labels={'wow_change_pct': 'WoW Change (%)', 'is_demand_spike': 'Statistical Spike', 'sku': 'SKU Code'},
            title="WoW Demand Growth by SKU (Red = Statistical Spike > 1.8σ)"
        )
        fig_bar.update_layout(showlegend=True, height=380, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_right:
        st.subheader("📉 Historical Trajectory (Top 5 Movers)")
        top5_skus = sorted_trends.head(5)['sku'].tolist()
        top5_df = df[df['sku'].isin(top5_skus)].sort_values('date')
        
        fig_line = px.line(
            top5_df,
            x='date',
            y='units_demanded',
            color='sku',
            labels={'units_demanded': 'Units Demanded', 'date': 'Date', 'sku': 'SKU'},
            title="Daily Units Demanded (Last 90 Days)"
        )
        fig_line.update_layout(height=380, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_line, use_container_width=True)

    # Interactive SKU Deep Dive & Scenario Simulation
    st.markdown("---")
    st.subheader("🔍 Interactive SKU Analysis & Spike Simulation")
    
    sku_options = trends['sku'].tolist()
    selected_sku = st.selectbox("Select SKU to inspect demand profile:", sku_options, index=0)

    sku_history = df[df['sku'] == selected_sku].sort_values('date').copy()
    sku_history['rolling_7d'] = sku_history['units_demanded'].rolling(7, min_periods=1).mean()
    sku_mean = sku_history['units_demanded'].mean()
    sku_std = sku_history['units_demanded'].std()
    spike_threshold = sku_mean + (1.8 * sku_std)

    fig_sku = go.Figure()
    fig_sku.add_trace(go.Scatter(x=sku_history['date'], y=sku_history['units_demanded'], mode='lines', name='Actual Demand', line=dict(color='#93C5FD', width=1.5)))
    fig_sku.add_trace(go.Scatter(x=sku_history['date'], y=sku_history['rolling_7d'], mode='lines', name='7-Day Rolling Average', line=dict(color='#2563EB', width=2.5)))
    fig_sku.add_trace(go.Scatter(x=sku_history['date'], y=[spike_threshold]*len(sku_history), mode='lines', name='Spike Threshold (Mean + 1.8σ)', line=dict(color='#DC2626', dash='dash', width=2)))

    fig_sku.update_layout(
        title=f"Demand History & Statistical Threshold for {selected_sku}",
        xaxis_title="Timeline",
        yaxis_title="Units Demanded",
        height=350,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig_sku, use_container_width=True)

    # Full SKU Table
    st.markdown("---")
    st.subheader("📋 Comprehensive SKU Demand Analytics Table")

    def highlight_spikes(row):
        if row['is_demand_spike']:
            return ['background-color: #FEE2E2; color: #991B1B'] * len(row)
        elif row['wow_change_pct'] > 0:
            return ['background-color: #EFF6FF; color: #1E40AF'] * len(row)
        return [''] * len(row)

    st.dataframe(
        sorted_trends.style.format({
            'recent_avg_demand': '{:.1f}',
            'wow_change_pct': '{:+.1f}%',
            'overall_mean_demand': '{:.1f}'
        }).apply(highlight_spikes, axis=1),
        use_container_width=True
    )