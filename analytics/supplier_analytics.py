"""
Supplier Performance Analysis — reliability scoring, lead time variance, risk index
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
import pandas as pd
import numpy as np
from data.storage import get_events_by_domain


def load_supplier_dataframe() -> pd.DataFrame:
    events = get_events_by_domain('supplier')
    if not events:
        return pd.DataFrame(columns=['supplier_id', 'date', 'lead_time_days', 'on_time_delivery', 'reliability_score'])
    rows = [e['payload'] for e in events]
    df = pd.DataFrame(rows)
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
    return df


def compute_supplier_risk() -> pd.DataFrame:
    df = load_supplier_dataframe()
    if df.empty or 'supplier_id' not in df.columns:
        return pd.DataFrame(columns=['supplier_id', 'on_time_rate', 'lead_time_variance', 'avg_reliability', 'trend', 'risk_index'])
    results = []

    for sup, group in df.groupby('supplier_id'):
        group = group.sort_values('date') if 'date' in group.columns else group
        on_time_rate = float(group['on_time_delivery'].mean()) if 'on_time_delivery' in group.columns else 0.95
        if pd.isna(on_time_rate):
            on_time_rate = 0.95

        lead_time_variance = float(group['lead_time_days'].std()) if ('lead_time_days' in group.columns and len(group) > 1) else 0.0
        if pd.isna(lead_time_variance):
            lead_time_variance = 0.0

        avg_reliability = float(group['reliability_score'].mean()) if 'reliability_score' in group.columns else 0.95
        if pd.isna(avg_reliability):
            avg_reliability = 0.95

        # trend: is reliability score declining recently vs earlier?
        if len(group) >= 10 and 'reliability_score' in group.columns:
            recent = float(group['reliability_score'].tail(5).mean())
            earlier = float(group['reliability_score'].head(5).mean())
            trend = "DECLINING" if recent < earlier - 0.03 else "STABLE"
        else:
            trend = "STABLE"

        # composite risk index (0-100, higher = riskier)
        risk_index = round(float((1 - on_time_rate) * 50 + (lead_time_variance * 3) + (1 - avg_reliability) * 30), 1)
        risk_index = max(0.0, min(100.0, risk_index))

        results.append({
            'supplier_id': sup,
            'on_time_rate': round(on_time_rate, 3),
            'lead_time_variance': round(lead_time_variance, 2),
            'avg_reliability': round(avg_reliability, 3),
            'trend': trend,
            'risk_index': risk_index
        })

    return pd.DataFrame(results).sort_values('risk_index', ascending=False)


if __name__ == "__main__":
    risk = compute_supplier_risk()
    print(f"Analyzed {len(risk)} suppliers")
    print(risk)