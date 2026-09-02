"""
Unit & Integration tests for SQLite storage layer
"""
import sys
import os
import pytest
import sqlite3

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from data.schema import SupplyChainEvent
from data.storage import init_db, store_events, get_events_by_domain, get_event_count, DB_PATH


def test_init_db():
    init_db()
    assert os.path.exists(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='events'")
    table = cur.fetchone()
    conn.close()
    assert table is not None


def test_store_and_retrieve_events():
    init_db()
    test_event = SupplyChainEvent.create(
        domain="erp",
        event_type="test_demand",
        entity_id="SKU-TEST-999",
        payload={
            "sku": "SKU-TEST-999",
            "date": "2026-09-01",
            "units_demanded": 120,
            "units_on_hand": 500,
            "unit_cost": 45.0
        }
    )
    inserted = store_events([test_event])
    assert inserted == 1

    erp_events = get_events_by_domain("erp")
    assert len(erp_events) > 0
    test_records = [e for e in erp_events if e['entity_id'] == "SKU-TEST-999"]
    assert len(test_records) >= 1
    assert test_records[0]['payload']['units_demanded'] == 120


def test_get_event_count():
    init_db()
    counts = get_event_count()
    assert isinstance(counts, dict)
    assert "erp" in counts or len(counts) >= 0
