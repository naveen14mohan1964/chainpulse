"""
AI output validation tests
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from ai.demand_ai import generate_demand_narrative
from ai.inventory_ai import generate_inventory_recommendations
from ai.supplier_ai import generate_supplier_narrative


def test_demand_narrative_not_empty():
    result = generate_demand_narrative()
    assert len(result['narrative']) > 50
    assert 'SKU' in result['narrative']


def test_inventory_narrative_references_data():
    result = generate_inventory_recommendations()
    assert len(result['narrative']) > 50


def test_supplier_narrative_references_data():
    result = generate_supplier_narrative()
    assert len(result['narrative']) > 50
    assert 'SUP' in result['narrative']