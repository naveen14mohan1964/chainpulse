import streamlit as st
import plotly.express as px
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from analytics.demand_analytics import compute_demand_trends, load_erp_dataframe


def render():
    st.title("📈 Demand Signal Dashboard")
    st.caption("Live demand trends · week-over-week changes · spike alerts")

    trends = compute_demand_trends()
    df = load_erp_dataframe()

    col1, col2, col3 = st.columns(3)
    col1.metric("SKUs Tracked", len(trends))
    col2.metric("Spikes Detected", int(trends['is_demand_spike'].sum()))
    col3.metric("Avg WoW Change", f"{trends['wow_change_pct'].mean():.1f}%")

    st.subheader("Week-over-Week Demand Change by SKU")
    fig = px.bar(trends.sort_values('wow_change_pct', ascending=False),
                 x='sku', y='wow_change_pct', color='is_demand_spike',
                 color_discrete_map={True: '#e74c3c', False: '#3498db'},
                 labels={'wow_change_pct': 'WoW Change (%)', 'is_demand_spike': 'Spike'})
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Demand Trend Over Time (Top 5 Movers)")
    top5 = trends.sort_values('wow_change_pct', ascending=False).head(5)['sku'].tolist()
    trend_df = df[df['sku'].isin(top5)]
    fig2 = px.line(trend_df.sort_values('date'), x='date', y='units_demanded', color='sku')
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Full SKU Demand Table")
    st.dataframe(trends.sort_values('wow_change_pct', ascending=False), use_container_width=True)