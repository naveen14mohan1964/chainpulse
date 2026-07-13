"""
Supplier Performance Analysis — reliability scoring, lead time variance, risk index
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
import pandas as pd
from data.storage import get_events_by_domain


def load_supplier_dataframe():
    events = get_events_by_domain('supplier')
    rows = [e['payload'] for e in events]
    df = pd.DataFrame(rows)
    df['date'] = pd.to_datetime(df['date'])
    return df


def compute_supplier_risk():
    df = load_supplier_dataframe()
    results = []

    for sup, group in df.groupby('supplier_id'):
        group = group.sort_values('date')
        on_time_rate = group['on_time_delivery'].mean()
        lead_time_variance = group['lead_time_days'].std()
        avg_reliability = group['reliability_score'].mean()

        # trend: is reliability score declining recently vs earlier?
        recent = group['reliability_score'].tail(15).mean()
        earlier = group['reliability_score'].head(15).mean()
        trend = "DECLINING" if recent < earlier - 0.03 else "STABLE"

        # composite risk index (0-100, higher = riskier)
        risk_index = round((1 - on_time_rate) * 50 + (lead_time_variance * 3) +
                            (1 - avg_reliability) * 30, 1)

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