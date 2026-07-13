import streamlit as st
import plotly.express as px
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from analytics.inventory_analytics import compute_inventory_positions


def render():
    st.title("📦 Inventory Position Board")
    st.caption("SKU-level stock status · reorder risk · overstock/stockout flags")

    positions = compute_inventory_positions()

    col1, col2, col3 = st.columns(3)
    col1.metric("Healthy", int((positions['risk_status'] == 'HEALTHY').sum()))
    col2.metric("Stockout Risk", int((positions['risk_status'] == 'STOCKOUT_RISK').sum()))
    col3.metric("Overstock Risk", int((positions['risk_status'] == 'OVERSTOCK_RISK').sum()))

    st.subheader("Risk Status Distribution")
    fig = px.pie(positions, names='risk_status', color='risk_status',
                 color_discrete_map={'HEALTHY': '#2ecc71', 'STOCKOUT_RISK': '#e74c3c',
                                      'OVERSTOCK_RISK': '#f39c12'})
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Current Stock vs Reorder Point")
    fig2 = px.bar(positions.sort_values('current_stock'), x='sku',
                   y=['current_stock', 'reorder_point'], barmode='group')
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Full Inventory Table")
    def highlight_risk(row):
        color = {'STOCKOUT_RISK': 'background-color: #ffcccc',
                 'OVERSTOCK_RISK': 'background-color: #fff3cd',
                 'HEALTHY': ''}
        return [color.get(row['risk_status'], '')] * len(row)
    st.dataframe(positions.style.apply(highlight_risk, axis=1), use_container_width=True)