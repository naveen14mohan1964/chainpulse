"""
Operational Screen: Live Multi-Domain Telemetry Ingestion & Data Gateway
Allows supply chain operators to input live events manually, upload bulk CSV datasets,
inspect the SQLite database audit log, and export clean data bundles for Power BI Desktop.
"""
import streamlit as st
import pandas as pd
import json
from datetime import datetime, timezone
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from data.schema import SupplyChainEvent
from data.storage import store_events, get_events_by_domain, get_event_count, init_db
from connectors.powerbi_export import generate_powerbi_dataset


def render():
    st.markdown('<div class="main-header">📥 Enterprise Data Integration Hub</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Multi-domain telemetry ingestion · manual data entry · bulk CSV loader · Power BI live feed connector</div>', unsafe_allow_html=True)

    # Ingestion stats banner
    counts = get_event_count()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("ERP Events Stored", f"{counts.get('erp', 0):,}")
    c2.metric("Supplier Events Stored", f"{counts.get('supplier', 0):,}")
    c3.metric("Logistics Events Stored", f"{counts.get('logistics', 0):,}")
    c4.metric("Total Event Store Size", f"{sum(counts.values()) if counts else 0:,} events")

    st.markdown("---")

    # Ingestion Tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 Ingest ERP Demand",
        "🏭 Ingest Supplier Update",
        "🚛 Ingest Logistics Status",
        "📂 Bulk CSV Loader",
        "📊 Power BI Data Feed",
        "📋 Event Store Audit Log"
    ])

    # TAB 1: ERP Demand Manual Entry
    with tab1:
        st.subheader("📊 Record Live ERP Demand & Stock Event")
        st.caption("Record new SKU consumption, warehouse physical count, and unit costing.")

        with st.form("erp_manual_form", clear_on_submit=False):
            fc1, fc2 = st.columns(2)
            with fc1:
                existing_skus = [f"SKU-{i:04d}" for i in range(1, 21)]
                sku_choice = st.selectbox("SKU Identifier:", existing_skus + ["-- Custom New SKU --"])
                if sku_choice == "-- Custom New SKU --":
                    sku = st.text_input("Enter Custom SKU Code:", value="SKU-9999")
                else:
                    sku = sku_choice
                
                demand_date = st.date_input("Event Date:", value=datetime.now(timezone.utc).date())
                unit_cost = st.number_input("Unit Cost (₹):", min_value=1.0, max_value=50000.0, value=150.0, step=10.0)

            with fc2:
                units_demanded = st.number_input("Units Demanded (Daily Sales/Orders):", min_value=0, max_value=10000, value=75, step=5)
                units_on_hand = st.number_input("Current Stock on Hand (Warehouse Count):", min_value=0, max_value=50000, value=350, step=25)

            submitted_erp = st.form_submit_button("💾 Commit ERP Event to Unified Store", type="primary", use_container_width=True)

            if submitted_erp:
                payload = {
                    "sku": sku,
                    "date": demand_date.strftime("%Y-%m-%d"),
                    "units_demanded": int(units_demanded),
                    "units_on_hand": int(units_on_hand),
                    "unit_cost": float(unit_cost)
                }
                event = SupplyChainEvent.create("erp", "demand_record", sku, payload)
                stored_count = store_events([event])
                if stored_count > 0:
                    st.success(f"✅ Successfully ingested ERP event for **{sku}**! Event UUID: `{event.metadata['event_id']}`")
                    st.info("💡 Real-time charts in the **Demand Signal Dashboard** and **Inventory Position Board** have been automatically updated!")

    # TAB 2: Supplier Manual Entry
    with tab2:
        st.subheader("🏭 Record Live Supplier Delivery Performance")
        st.caption("Log supplier delivery updates, order fulfillment percentages, and reliability metrics.")

        with st.form("supplier_manual_form", clear_on_submit=False):
            sc1, sc2 = st.columns(2)
            with sc1:
                existing_sups = [f"SUP-{i:03d}" for i in range(1, 11)]
                sup_choice = st.selectbox("Supplier ID:", existing_sups + ["-- Custom New Supplier --"])
                if sup_choice == "-- Custom New Supplier --":
                    supplier_id = st.text_input("Enter Custom Supplier ID:", value="SUP-999")
                else:
                    supplier_id = sup_choice

                sup_date = st.date_input("Delivery Date:", value=datetime.now(timezone.utc).date())
                lead_time_days = st.slider("Observed Lead Time (Days):", min_value=1, max_value=30, value=6)

            with sc2:
                on_time_delivery = st.checkbox("Shipment Delivered On-Time?", value=True)
                fulfillment_rate = st.slider("Order Fulfillment Rate (%):", min_value=0.0, max_value=100.0, value=95.0, step=1.0) / 100.0
                reliability_score = st.slider("Calculated Reliability Score:", min_value=0.0, max_value=1.0, value=0.92, step=0.01)

            submitted_sup = st.form_submit_button("💾 Commit Supplier Event to Unified Store", type="primary", use_container_width=True)

            if submitted_sup:
                payload = {
                    "supplier_id": supplier_id,
                    "date": sup_date.strftime("%Y-%m-%d"),
                    "lead_time_days": int(lead_time_days),
                    "on_time_delivery": bool(on_time_delivery),
                    "fulfillment_rate": float(fulfillment_rate),
                    "reliability_score": float(reliability_score)
                }
                event = SupplyChainEvent.create("supplier", "delivery_update", supplier_id, payload)
                stored_count = store_events([event])
                if stored_count > 0:
                    st.success(f"✅ Successfully ingested Supplier event for **{supplier_id}**! Event UUID: `{event.metadata['event_id']}`")
                    st.info("💡 Real-time risk rankings in the **Supplier & Logistics Tracker** have been updated!")

    # TAB 3: Logistics Manual Entry
    with tab3:
        st.subheader("🚛 Record Live Freight Lane Shipment Status")
        st.caption("Track in-transit freight, transit delays, and customs hold events across shipping corridors.")

        with st.form("logistics_manual_form", clear_on_submit=False):
            lc1, lc2 = st.columns(2)
            with lc1:
                lanes = ["LANE-MUM-DEL", "LANE-BLR-CHN", "LANE-DEL-KOL", "LANE-CHN-HYD", "LANE-PUN-MUM"]
                lane_choice = st.selectbox("Logistics Corridor Lane:", lanes + ["-- Custom Lane --"])
                if lane_choice == "-- Custom Lane --":
                    lane_id = st.text_input("Enter Custom Corridor Code:", value="LANE-DEL-BOM")
                else:
                    lane_id = lane_choice

                shipment_id = st.text_input("Shipment Consignment ID:", value=f"SHP-{datetime.now().strftime('%H%M%S')}")
                log_date = st.date_input("Tracking Status Date:", value=datetime.now(timezone.utc).date())

            with lc2:
                status = st.selectbox("Transit Status:", ["in_transit", "delivered", "delayed", "customs_hold"])
                delay_days = st.number_input("Recorded Delay (Days):", min_value=0, max_value=60, value=2 if status == "delayed" else 0)
                distance_km = st.number_input("Transit Route Distance (KM):", min_value=50, max_value=10000, value=1400, step=50)

            submitted_log = st.form_submit_button("💾 Commit Logistics Event to Unified Store", type="primary", use_container_width=True)

            if submitted_log:
                payload = {
                    "lane_id": lane_id,
                    "date": log_date.strftime("%Y-%m-%d"),
                    "shipment_id": shipment_id,
                    "status": status,
                    "delay_days": int(delay_days),
                    "distance_km": int(distance_km)
                }
                event = SupplyChainEvent.create("logistics", "shipment_status", lane_id, payload)
                stored_count = store_events([event])
                if stored_count > 0:
                    st.success(f"✅ Successfully ingested Logistics event for **{lane_id}**! Event UUID: `{event.metadata['event_id']}`")
                    st.info("💡 Corridor latency analytics in **Supplier & Logistics Tracker** updated!")

    # TAB 4: Bulk CSV File Upload
    with tab4:
        st.subheader("📂 Bulk CSV / Excel File Ingestion")
        st.caption("Upload external ERP exports, supplier audit spreadsheets, or logistics telemetry in batch.")

        target_domain = st.selectbox("Select Target Domain for Ingestion:", ["erp", "supplier", "logistics"])
        
        uploaded_file = st.file_uploader(f"Upload CSV File for {target_domain.upper()} Domain:", type=["csv"])

        if uploaded_file is not None:
            try:
                csv_df = pd.read_csv(uploaded_file)
                st.write("📊 **Uploaded Data Preview:**", csv_df.head(5))
                st.caption(f"Total Rows Detected: **{len(csv_df)}** records")

                if st.button(f"🚀 Ingest All {len(csv_df)} Records into SQLite Store", type="primary"):
                    events = []
                    event_type_map = {
                        "erp": "demand_record",
                        "supplier": "delivery_update",
                        "logistics": "shipment_status"
                    }
                    entity_col_map = {
                        "erp": "sku",
                        "supplier": "supplier_id",
                        "logistics": "lane_id"
                    }
                    
                    ent_col = entity_col_map[target_domain]
                    for _, row in csv_df.iterrows():
                        payload = row.to_dict()
                        entity_id = str(payload.get(ent_col, f"ID-{_}"))
                        event = SupplyChainEvent.create(target_domain, event_type_map[target_domain], entity_id, payload)
                        events.append(event)

                    stored_num = store_events(events)
                    st.success(f"🎉 Successfully ingested **{stored_num}** bulk events into domain `{target_domain}`!")
                    st.rerun()
            except Exception as e:
                st.error(f"Error reading CSV file: {e}")

    # TAB 5: Power BI Live Data Feed
    with tab5:
        st.subheader("📊 Power BI Desktop Live Data Feed Connector")
        st.caption("Export consolidated multi-dimensional datasets optimized for Microsoft Power BI Desktop dashboards.")

        pb_data = generate_powerbi_dataset()
        st.json(pb_data['metadata'])

        st.markdown("### 📥 Download Power BI Star-Schema Datasets:")
        pb_c1, pb_c2 = st.columns(2)
        with pb_c1:
            st.download_button(
                label="📊 Download Full JSON Dataset for Power BI Web Feed",
                data=json.dumps(pb_data, indent=2),
                file_name="chainpulse_powerbi_feed.json",
                mime="application/json",
                use_container_width=True
            )
        with pb_c2:
            st.info("💡 Open **Power BI Desktop** > **Get Data** > **JSON / CSV** and select this file to populate your executive reports!")

    # TAB 6: Live Event Store Audit Log
    with tab6:
        st.subheader("📋 Canonical Event Store Audit Explorer")
        st.caption("Inspect live rows stored in SQLite database (`chainpulse.db`).")

        audit_domain = st.selectbox("Filter Audit Log by Domain:", ["all", "erp", "supplier", "logistics"])
        
        if audit_domain == "all":
            all_events = []
            for d in ["erp", "supplier", "logistics"]:
                all_events.extend(get_events_by_domain(d))
        else:
            all_events = get_events_by_domain(audit_domain)

        if all_events:
            audit_rows = []
            for e in reversed(all_events[-50:]):  # Last 50 events
                audit_rows.append({
                    "Event ID": e['metadata'].get('event_id', '')[:8] + "...",
                    "Domain": e['domain'],
                    "Event Type": e['event_type'],
                    "Entity ID": e['entity_id'],
                    "Ingested At": e['metadata'].get('ingested_at', ''),
                    "Payload Summary": str(e['payload'])[:60] + "..."
                })
            st.dataframe(pd.DataFrame(audit_rows), use_container_width=True)
        else:
            st.info("No events found for the selected domain.")
