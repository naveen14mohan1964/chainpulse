"""
Unit tests for Unified Supply Chain Event Schema
"""
import sys
import os
import pytest
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from data.schema import SupplyChainEvent


def test_event_creation():
    payload = {"sku": "SKU-0001", "units_demanded": 50}
    event = SupplyChainEvent.create(
        domain="erp",
        event_type="demand_record",
        entity_id="SKU-0001",
        payload=payload
    )

    assert event.domain == "erp"
    assert event.event_type == "demand_record"
    assert event.entity_id == "SKU-0001"
    assert event.payload == payload
    assert "event_id" in event.metadata
    assert event.metadata["schema_version"] == "1.0"
    assert "ingested_at" in event.metadata


def test_event_to_dict():
    payload = {"supplier_id": "SUP-001", "reliability_score": 0.95}
    event = SupplyChainEvent.create(
        domain="supplier",
        event_type="delivery_update",
        entity_id="SUP-001",
        payload=payload
    )
    d = event.to_dict()

    assert isinstance(d, dict)
    assert d["domain"] == "supplier"
    assert d["payload"]["supplier_id"] == "SUP-001"
    assert isinstance(d["metadata"]["event_id"], str)
    assert len(d["metadata"]["event_id"]) > 10


def test_iso_timestamp_validity():
    event = SupplyChainEvent.create(
        domain="logistics",
        event_type="shipment_status",
        entity_id="LANE-MUM-DEL",
        payload={"delay_days": 2}
    )
    # Validate timestamp is parseable ISO 8601
    dt = datetime.fromisoformat(event.timestamp)
    assert dt is not None
