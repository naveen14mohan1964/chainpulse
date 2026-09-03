"""
Unit tests for Procurement Engine and Power BI Export module
"""
import pytest
from analytics.inventory_analytics import compute_inventory_positions
from analytics.procurement_engine import generate_recommended_purchase_orders, generate_po_invoice_text
from connectors.powerbi_export import generate_powerbi_dataset, export_powerbi_csv_bundle


def test_abc_xyz_segmentation_columns():
    pos = compute_inventory_positions()
    assert not pos.empty
    assert 'abc_class' in pos.columns
    assert 'xyz_class' in pos.columns
    assert 'segment' in pos.columns
    assert 'eoq' in pos.columns
    assert pos['abc_class'].isin(['A', 'B', 'C']).all()
    assert pos['xyz_class'].isin(['X', 'Y', 'Z']).all()


def test_automated_purchase_order_generation():
    orders = generate_recommended_purchase_orders()
    assert not orders.empty
    assert 'po_number' in orders.columns
    assert 'assigned_supplier' in orders.columns
    assert 'order_quantity' in orders.columns
    assert (orders['order_quantity'] > 0).all()
    assert (orders['total_po_value_inr'] > 0).all()


def test_po_invoice_text_formatting():
    orders = generate_recommended_purchase_orders()
    first_order = orders.iloc[0].to_dict()
    invoice_text = generate_po_invoice_text(first_order)
    assert len(invoice_text) > 100
    assert "CHAINPULSE SCM ENTERPRISE PROCUREMENT" in invoice_text
    assert first_order['po_number'] in invoice_text


def test_powerbi_dataset_structure():
    dataset = generate_powerbi_dataset()
    assert isinstance(dataset, dict)
    assert 'metadata' in dataset
    assert 'tables' in dataset
    assert 'dim_sku_master' in dataset['tables']
    assert len(dataset['tables']['dim_sku_master']) > 0
