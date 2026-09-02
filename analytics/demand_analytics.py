"""
Demand Modelling — time-series trend detection, spike identification
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
import pandas as pd
from data.storage import get_events_by_domain


def load_erp_dataframe() -> pd.DataFrame:
    events = get_events_by_domain('erp')
    if not events:
        return pd.DataFrame(columns=['sku', 'date', 'units_demanded', 'units_on_hand', 'unit_cost'])
    rows = [e['payload'] for e in events]
    df = pd.DataFrame(rows)
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
    return df


def compute_demand_trends() -> pd.DataFrame:
    df = load_erp_dataframe()
    if df.empty or 'sku' not in df.columns:
        return pd.DataFrame(columns=['sku', 'recent_avg_demand', 'wow_change_pct', 'is_demand_spike', 'overall_mean_demand'])
    results = []

    for sku, group in df.groupby('sku'):
        group = group.sort_values('date') if 'date' in group.columns else group
        group['rolling_avg_7d'] = group['units_demanded'].rolling(7, min_periods=1).mean()

        recent_avg = float(group['units_demanded'].tail(7).mean())
        prior_avg = float(group['units_demanded'].iloc[-14:-7].mean()) if len(group) >= 14 else recent_avg
        wow_change_pct = ((recent_avg - prior_avg) / prior_avg * 100) if prior_avg > 0 else 0.0

        # spike detection: recent demand > 1.8x std dev above the SKU's overall mean
        overall_mean = float(group['units_demanded'].mean())
        overall_std = float(group['units_demanded'].std()) if len(group) > 1 else 0.0
        if pd.isna(overall_std):
            overall_std = 0.0
        is_spike = recent_avg > (overall_mean + 1.8 * overall_std) if overall_std > 0 else False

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