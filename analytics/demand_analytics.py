"""
Demand Modelling — time-series trend detection, spike identification
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
import pandas as pd
from data.storage import get_events_by_domain


def load_erp_dataframe():
    events = get_events_by_domain('erp')
    rows = [e['payload'] for e in events]
    df = pd.DataFrame(rows)
    df['date'] = pd.to_datetime(df['date'])
    return df


def compute_demand_trends():
    df = load_erp_dataframe()
    results = []

    for sku, group in df.groupby('sku'):
        group = group.sort_values('date')
        group['rolling_avg_7d'] = group['units_demanded'].rolling(7, min_periods=1).mean()

        recent_avg = group['units_demanded'].tail(7).mean()
        prior_avg = group['units_demanded'].iloc[-14:-7].mean() if len(group) >= 14 else recent_avg
        wow_change_pct = ((recent_avg - prior_avg) / prior_avg * 100) if prior_avg > 0 else 0

        # spike detection: recent demand > 1.8x the SKU's overall mean
        overall_mean = group['units_demanded'].mean()
        overall_std = group['units_demanded'].std()
        is_spike = recent_avg > (overall_mean + 1.8 * overall_std)

        results.append({
            'sku': sku,
            'recent_avg_demand': round(recent_avg, 1),
            'wow_change_pct': round(wow_change_pct, 1),
            'is_demand_spike': bool(is_spike),
            'overall_mean_demand': round(overall_mean, 1)
        })

    return pd.DataFrame(results)


if __name__ == "__main__":
    trends = compute_demand_trends()
    print(f"Analyzed {len(trends)} SKUs")
    print(trends.sort_values('wow_change_pct', ascending=False).head(5))
    print(f"\nSpikes detected: {trends['is_demand_spike'].sum()}")