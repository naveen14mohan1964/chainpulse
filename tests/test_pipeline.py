"""
Integration tests: connector -> unified schema -> storage
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from connectors.erp_connector import generate_erp_events
from connectors.supplier_connector import generate_supplier_events
from connectors.logistics_connector import generate_logistics_events
from data.schema import SupplyChainEvent


def test_erp_events_generated():
    events = generate_erp_events(days=5)
    assert len(events) == 100  # 5 days * 20 SKUs
    assert all(isinstance(e, SupplyChainEvent) for e in events)


def test_erp_event_schema_compliance():
    events = generate_erp_events(days=1)
    e = events[0].to_dict()
    assert e['domain'] == 'erp'
    assert 'sku' in e['payload']
    assert 'event_id' in e['metadata']


def test_supplier_events_generated():
    events = generate_supplier_events(days=5)
    assert len(events) == 50  # 5 days * 10 suppliers
    assert all(e.domain == 'supplier' for e in events)


def test_logistics_events_generated():
    events = generate_logistics_events(days=5)
    assert len(events) == 25  # 5 days * 5 lanes
    assert all(e.domain == 'logistics' for e in events)


def test_no_negative_demand():
    events = generate_erp_events(days=10)
    assert all(e.payload['units_demanded'] >= 0 for e in events)


def test_reliability_score_bounds():
    events = generate_supplier_events(days=10)
    assert all(0 <= e.payload['reliability_score'] <= 1 for e in events)