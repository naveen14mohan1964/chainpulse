"""
Analytics accuracy tests
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from connectors.pipeline import run_pipeline
from analytics.demand_analytics import compute_demand_trends
from analytics.inventory_analytics import compute_inventory_positions
from analytics.supplier_analytics import compute_supplier_risk
import pytest


@pytest.fixture(scope="module", autouse=True)
def setup_data():
    run_pipeline(days=90)


def test_demand_trends_shape():
    trends = compute_demand_trends()
    assert len(trends) >= 20  # At least 20 SKUs
    assert set(trends.columns) == {'sku', 'recent_avg_demand', 'wow_change_pct',
                                    'is_demand_spike', 'overall_mean_demand'}


def test_demand_values_reasonable():
    trends = compute_demand_trends()
    assert (trends['recent_avg_demand'] >= 0).all()
    assert trends['recent_avg_demand'].max() < 1000  # sanity bound


def test_inventory_positions_shape():
    positions = compute_inventory_positions()
    assert len(positions) >= 20
    assert positions['risk_status'].isin(['HEALTHY', 'STOCKOUT_RISK', 'OVERSTOCK_RISK']).all()


def test_inventory_reorder_point_positive():
    positions = compute_inventory_positions()
    assert (positions['reorder_point'] > 0).all()
    assert (positions['safety_stock'] >= 0).all()


def test_supplier_risk_shape():
    risk = compute_supplier_risk()
    assert len(risk) >= 10  # At least 10 suppliers
    assert risk['trend'].isin(['DECLINING', 'STABLE']).all()


def test_supplier_risk_index_bounds():
    risk = compute_supplier_risk()
    assert (risk['risk_index'] >= 0).all()
    assert (risk['on_time_rate'] >= 0).all() and (risk['on_time_rate'] <= 1).all()