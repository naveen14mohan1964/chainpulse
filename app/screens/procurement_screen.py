"""
Operational Screen: Automated Procurement & Purchase Order (PO) Lifecycle Hub
Generates recommended purchase orders, manages approval workflows,
and prints formal procurement invoices.
"""
import streamlit as st
import pandas as pd
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from analytics.procurement_engine import generate_recommended_purchase_orders, generate_po_invoice_text


def render():
    st.markdown('<div class="main-header">⚡ Automated Procurement & PO Hub</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Automated purchase order batching · approval workflows · supplier allocation · formal invoice generation</div>', unsafe_allow_html=True)

    # Initialize PO state in session if not present
    if 'po_dataframe' not in st.session_state:
        st.session_state['po_dataframe'] = generate_recommended_purchase_orders()

    po_df = st.session_state['po_dataframe']

    if po_df.empty:
        st.info("No active replenishment orders pending. All SKU inventory levels are optimal.")
        return

    # Procurement Summary Banners
    total_pos = len(po_df)
    total_val = po_df['total_po_value_inr'].sum()
    urgent_count = int((po_df['priority'] == 'URGENT').sum())
    approved_count = int((po_df['status'] == 'APPROVED').sum())

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pending Purchase Orders", f"{total_pos} POs")
    c2.metric("Total Replenishment Capital", f"₹{total_val:,.2f}")
    c3.metric("Urgent Replenishments", f"{urgent_count} POs", delta="Stockout Risk" if urgent_count > 0 else "Normal", delta_color="inverse")
    c4.metric("Approved Orders", f"{approved_count} / {total_pos}", delta="Ready for Dispatch")

    st.markdown("---")

    # Workflow Actions Toolbar
    col_act1, col_act2, col_act3 = st.columns([1, 1, 2])
    with col_act1:
        if st.button("✅ Approve All Pending POs", type="primary", use_container_width=True):
            st.session_state['po_dataframe']['status'] = 'APPROVED'
            st.success("All pending Purchase Orders have been authorized by Chief Supply Chain Officer!")
            st.rerun()

    with col_act2:
        if st.button("🔄 Regenerate PO Recommendations", use_container_width=True):
            st.session_state['po_dataframe'] = generate_recommended_purchase_orders()
            st.rerun()

    st.markdown("---")

    # Interactive Purchase Order Table with Status Chips
    st.subheader("📋 Active Purchase Order Batch Queue")

    def highlight_po_row(row):
        if row['priority'] == 'URGENT':
            return ['background-color: #FEE2E2; color: #991B1B'] * len(row)
        elif row['status'] == 'APPROVED':
            return ['background-color: #ECFDF5; color: #065F46'] * len(row)
        return [''] * len(row)

    st.dataframe(
        po_df.style.format({
            'unit_cost_inr': '₹{:,.2f}',
            'total_po_value_inr': '₹{:,.2f}',
            'order_quantity': '{:,}'
        }).apply(highlight_po_row, axis=1),
        use_container_width=True
    )

    # Detailed Invoice Inspector & Download
    st.markdown("---")
    st.subheader("📄 Formal Purchase Order Manifest & Invoice Inspector")

    po_options = po_df['po_number'].tolist()
    selected_po = st.selectbox("Select PO to inspect formal manifest:", po_options)
    
    selected_record = po_df[po_df['po_number'] == selected_po].iloc[0].to_dict()
    invoice_text = generate_po_invoice_text(selected_record)

    st.code(invoice_text, language="text")

    # Download manifest button
    st.download_button(
        label=f"📥 Download Formal Manifest for {selected_po} (.txt)",
        data=invoice_text,
        file_name=f"{selected_po}_manifest.txt",
        mime="text/plain",
        use_container_width=True
    )
