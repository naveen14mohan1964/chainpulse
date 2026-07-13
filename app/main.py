"""
ChainPulse — Intelligent Supply Chain Management System
Main Streamlit App
"""
import streamlit as st

st.set_page_config(page_title="ChainPulse", layout="wide", page_icon="📦")

st.sidebar.title("📦 ChainPulse")
st.sidebar.caption("Intelligent Supply Chain Management")
page = st.sidebar.radio("Navigate", [
    "Demand Signal Dashboard",
    "Inventory Position Board",
    "Supplier Performance Tracker",
    "AI Insight Hub"
])

st.sidebar.divider()
st.sidebar.caption("S4-I-03 · Naveenkumar Mohankumar · P441")

if page == "Demand Signal Dashboard":
    import screens.demand_screen as screen
    screen.render()
elif page == "Inventory Position Board":
    import screens.inventory_screen as screen
    screen.render()
elif page == "Supplier Performance Tracker":
    import screens.supplier_screen as screen
    screen.render()
elif page == "AI Insight Hub":
    import screens.insight_screen as screen
    screen.render()