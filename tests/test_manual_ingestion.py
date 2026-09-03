"""
Unit & Integration tests for Live Multi-Domain Telemetry Ingestion
"""
import pytest
from datetime import datetime, timezone
from data.schema import SupplyChainEvent
from data.storage import store_events, get_events_by_domain


def test_manual_erp_event_ingestion():
    payload = {
        "sku": "SKU-LIVE-001",
        "date": "2026-09-03",
        "units_demanded": 95,
        "units_on_hand": 400,
        "unit_cost": 220.0
    }
    event = SupplyChainEvent.create("erp", "demand_record", "SKU-LIVE-001", payload)
    stored = store_events([event])
    assert stored == 1

    erp_events = get_events_by_domain("erp")
    live_records = [e for e in erp_events if e['entity_id'] == "SKU-LIVE-001"]
    assert len(live_records) >= 1
    assert live_records[0]['payload']['units_demanded'] == 95


def test_manual_supplier_event_ingestion():
    payload = {
        "supplier_id": "SUP-LIVE-001",
        "date": "2026-09-03",
        "lead_time_days": 4,
        "on_time_delivery": True,
        "fulfillment_rate": 0.99,
        "reliability_score": 0.98
    }
    event = SupplyChainEvent.create("supplier", "delivery_update", "SUP-LIVE-001", payload)
    stored = store_events([event])
    assert stored == 1

    sup_events = get_events_by_domain("supplier")
    live_records = [e for e in sup_events if e['entity_id'] == "SUP-LIVE-001"]
    assert len(live_records) >= 1
    assert live_records[0]['payload']['reliability_score'] == 0.98


def test_manual_logistics_event_ingestion():
    payload = {
        "lane_id": "LANE-MUM-DEL",
        "date": "2026-09-03",
        "shipment_id": "SHP-LIVE-9999",
        "status": "customs_hold",
        "delay_days": 3,
        "distance_km": 1400
    }
    event = SupplyChainEvent.create("logistics", "shipment_status", "LANE-MUM-DEL", payload)
    stored = store_events([event])
    assert stored == 1

    log_events = get_events_by_domain("logistics")
    live_records = [e for e in log_events if e['payload'].get('shipment_id') == "SHP-LIVE-9999"]
    assert len(live_records) >= 1
    assert live_records[0]['payload']['status'] == "customs_hold"
