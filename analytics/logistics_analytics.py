"""
Logistics Performance Analytics — lane delay analysis, status distributions, logistics risk scoring
"""
import sys
import os
import pandas as pd
from datetime import datetime

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from data.storage import get_events_by_domain


def load_logistics_dataframe() -> pd.DataFrame:
    """Loads and formats all logistics domain events from the SQLite store."""
    events = get_events_by_domain('logistics')
    if not events:
        return pd.DataFrame(columns=['lane_id', 'date', 'shipment_id', 'status', 'delay_days', 'distance_km'])
    rows = [e['payload'] for e in events]
    df = pd.DataFrame(rows)
    df['date'] = pd.to_datetime(df['date'])
    return df


def compute_logistics_metrics() -> pd.DataFrame:
    """
    Computes lane-level performance metrics:
    - Average delay (days)
    - Max delay (days)
    - Delay rate (% of shipments delayed)
    - Customs hold count
    - Composite lane risk index (0 - 100)
    """
    df = load_logistics_dataframe()
    if df.empty:
        return pd.DataFrame()

    results = []
    for lane, group in df.groupby('lane_id'):
        total_shipments = len(group)
        delayed_count = len(group[group['status'] == 'delayed'])
        customs_holds = len(group[group['status'] == 'customs_hold'])
        avg_delay = group['delay_days'].mean()
        max_delay = group['delay_days'].max()
        avg_distance = group['distance_km'].mean()

        delay_rate_pct = (delayed_count / total_shipments) * 100 if total_shipments > 0 else 0
        customs_rate_pct = (customs_holds / total_shipments) * 100 if total_shipments > 0 else 0

        # Composite Lane Risk (0 to 100)
        lane_risk = round(min(100.0, (avg_delay * 15.0) + (delay_rate_pct * 0.8) + (customs_rate_pct * 0.6)), 1)
        risk_level = "HIGH_RISK" if lane_risk > 50 else ("MODERATE_RISK" if lane_risk > 25 else "LOW_RISK")

        results.append({
            'lane_id': lane,
            'total_shipments': total_shipments,
            'avg_delay_days': round(avg_delay, 1),
            'max_delay_days': int(max_delay),
            'delay_rate_pct': round(delay_rate_pct, 1),
            'customs_holds': customs_holds,
            'avg_distance_km': round(avg_distance, 0),
            'lane_risk_score': lane_risk,
            'risk_level': risk_level
        })

    return pd.DataFrame(results).sort_values('lane_risk_score', ascending=False)


def compute_shipment_status_summary() -> pd.DataFrame:
    """Computes overall distribution of shipment statuses across the network."""
    df = load_logistics_dataframe()
    if df.empty:
        return pd.DataFrame(columns=['status', 'count', 'percentage'])
    
    counts = df['status'].value_counts().reset_index()
    counts.columns = ['status', 'count']
    counts['percentage'] = round((counts['count'] / len(df)) * 100, 1)
    return counts


if __name__ == "__main__":
    metrics = compute_logistics_metrics()
    print("=== LOGISTICS LANE PERFORMANCE METRICS ===")
    print(metrics)
    print("\n=== STATUS BREAKDOWN ===")
    print(compute_shipment_status_summary())
