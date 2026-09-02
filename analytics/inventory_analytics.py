"""
Inventory Optimization — safety stock, reorder point, overstock/stockout risk
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
import pandas as pd
import numpy as np
from data.storage import get_events_by_domain

Z_SCORE_95 = 1.65  # service level factor for safety stock (95% service level)
AVG_LEAD_TIME_DAYS = 7


def load_erp_dataframe() -> pd.DataFrame:
    events = get_events_by_domain('erp')
    if not events:
        return pd.DataFrame(columns=['sku', 'date', 'units_demanded', 'units_on_hand', 'unit_cost'])
    rows = [e['payload'] for e in events]
    df = pd.DataFrame(rows)
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
    return df


def compute_inventory_positions() -> pd.DataFrame:
    df = load_erp_dataframe()
    if df.empty or 'sku' not in df.columns:
        return pd.DataFrame(columns=['sku', 'current_stock', 'reorder_point', 'safety_stock', 'risk_status'])
    results = []

    for sku, group in df.groupby('sku'):
        group = group.sort_values('date') if 'date' in group.columns else group
        demand_mean = float(group['units_demanded'].mean()) if 'units_demanded' in group.columns else 0.0
        demand_std = float(group['units_demanded'].std()) if 'units_demanded' in group.columns else 0.0
        if pd.isna(demand_std) or demand_std == 0:
            demand_std = max(1.0, demand_mean * 0.2)

        stock_series = group['units_on_hand'].dropna() if 'units_on_hand' in group.columns else pd.Series()
        current_stock = float(stock_series.iloc[-1]) if not stock_series.empty else demand_mean * 5

        # Safety stock formula: Z * std_dev * sqrt(lead_time)
        safety_stock = Z_SCORE_95 * demand_std * np.sqrt(AVG_LEAD_TIME_DAYS)
        reorder_point = (demand_mean * AVG_LEAD_TIME_DAYS) + safety_stock

        if current_stock < reorder_point * 0.5:
            risk = "STOCKOUT_RISK"
        elif current_stock > reorder_point * 2.5:
            risk = "OVERSTOCK_RISK"
        else:
            risk = "HEALTHY"

        results.append({
            'sku': sku,
            'current_stock': int(round(current_stock)),
            'reorder_point': round(reorder_point, 1),
            'safety_stock': round(safety_stock, 1),
            'risk_status': risk
        })

    return pd.DataFrame(results)


if __name__ == "__main__":
    positions = compute_inventory_positions()
    print(f"Analyzed {len(positions)} SKUs")
    print(positions.head())
    print(f"\nRisk breakdown:\n{positions['risk_status'].value_counts()}")