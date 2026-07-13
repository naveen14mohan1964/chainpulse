import streamlit as st
import plotly.express as px
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from analytics.supplier_analytics import compute_supplier_risk


def render():
    st.title("🚚 Supplier Performance Tracker")
    st.caption("Continuous reliability scores · lead time variance · delay trends")

    risk = compute_supplier_risk()

    col1, col2, col3 = st.columns(3)
    col1.metric("Suppliers Tracked", len(risk))
    col2.metric("Declining Trend", int((risk['trend'] == 'DECLINING').sum()))
    col3.metric("Avg Risk Index", f"{risk['risk_index'].mean():.1f}")

    st.subheader("Supplier Risk Index Ranking")
    fig = px.bar(risk.sort_values('risk_index', ascending=True), x='risk_index', y='supplier_id',
                 orientation='h', color='trend',
                 color_discrete_map={'DECLINING': '#e74c3c', 'STABLE': '#2ecc71'})
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("On-Time Rate vs Lead Time Variance")
    fig2 = px.scatter(risk, x='lead_time_variance', y='on_time_rate', size='risk_index',
                       color='trend', hover_name='supplier_id',
                       color_discrete_map={'DECLINING': '#e74c3c', 'STABLE': '#2ecc71'})
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Full Supplier Risk Table")
    st.dataframe(risk, use_container_width=True)