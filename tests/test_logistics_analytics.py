"""
Unit tests for Logistics Analytics module
"""
import sys
import os
import pytest
import pandas as pd

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from connectors.pipeline import run_pipeline
from analytics.logistics_analytics import (
    load_logistics_dataframe,
    compute_logistics_metrics,
    compute_shipment_status_summary
)


@pytest.fixture(scope="module", autouse=True)
def ensure_data():
    run_pipeline(days=30)


def test_load_logistics_dataframe():
    df = load_logistics_dataframe()
    assert not df.empty
    assert 'lane_id' in df.columns
    assert 'delay_days' in df.columns
    assert 'status' in df.columns


def test_compute_logistics_metrics():
    metrics = compute_logistics_metrics()
    assert not metrics.empty
    assert len(metrics) == 5  # 5 standard corridors
    assert 'lane_risk_score' in metrics.columns
    assert 'risk_level' in metrics.columns
    assert (metrics['lane_risk_score'] >= 0).all()
    assert (metrics['lane_risk_score'] <= 100).all()
    assert metrics['risk_level'].isin(['HIGH_RISK', 'MODERATE_RISK', 'LOW_RISK']).all()


def test_compute_shipment_status_summary():
    summary = compute_shipment_status_summary()
    assert not summary.empty
    assert 'status' in summary.columns
    assert 'count' in summary.columns
    assert 'percentage' in summary.columns
    assert (summary['count'] > 0).all()
