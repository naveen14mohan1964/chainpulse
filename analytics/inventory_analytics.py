"""
Multi-Echelon Inventory Optimization (MEIO) & Portfolio Analytics
Includes:
- Dynamic Safety Stock with variable Service Levels (90%, 95%, 98%, 99%)
- Economic Order Quantity (EOQ) calculation
- ABC / XYZ Portfolio Segmentation Matrix
- Working Capital Exposure & Stockout/Overstock Risk Classification
"""
import sys
import os
import pandas as pd
import numpy as np

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from data.storage import get_events_by_domain

# Service Level Z-Score Mapping
SERVICE_LEVEL_Z = {
    "90%": 1.28,
    "95%": 1.65,
    "98%": 2.05,
    "99%": 2.33
}

AVG_LEAD_TIME_DAYS = 7
DEFAULT_ORDER_COST = 50.0   # S: Fixed setup/order cost in ₹
HOLDING_COST_RATE = 0.20    # H: 20% annual holding cost rate


def load_erp_dataframe() -> pd.DataFrame:
    events = get_events_by_domain('erp')
    if not events:
        return pd.DataFrame(columns=['sku', 'date', 'units_demanded', 'units_on_hand', 'unit_cost'])
    rows = [e['payload'] for e in events]
    df = pd.DataFrame(rows)
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'])
    return df


def compute_inventory_positions(service_level: str = "95%") -> pd.DataFrame:
    """
    Computes comprehensive inventory metrics including safety stock, reorder point,
    risk status, ABC/XYZ classification, and EOQ.
    """
    df = load_erp_dataframe()
    if df.empty or 'sku' not in df.columns:
        return pd.DataFrame(columns=[
            'sku', 'current_stock', 'unit_cost', 'total_stock_value',
            'reorder_point', 'safety_stock', 'eoq', 'risk_status',
            'abc_class', 'xyz_class', 'segment'
        ])

    z_score = SERVICE_LEVEL_Z.get(service_level, 1.65)
    results = []

    # First pass: Aggregate demand statistics per SKU
    sku_stats = []
    for sku, group in df.groupby('sku'):
        group = group.sort_values('date') if 'date' in group.columns else group
        demand_mean = float(group['units_demanded'].mean()) if 'units_demanded' in group.columns else 0.0
        demand_std = float(group['units_demanded'].std()) if 'units_demanded' in group.columns else 0.0
        if pd.isna(demand_std) or demand_std == 0:
            demand_std = max(1.0, demand_mean * 0.2)

        stock_series = group['units_on_hand'].dropna() if 'units_on_hand' in group.columns else pd.Series()
        current_stock = float(stock_series.iloc[-1]) if not stock_series.empty else demand_mean * 5
        unit_cost = float(group['unit_cost'].iloc[-1]) if 'unit_cost' in group.columns and not group['unit_cost'].empty else 100.0

        # Annual demand estimate (daily * 365)
        annual_demand = demand_mean * 365
        holding_cost = max(1.0, unit_cost * HOLDING_COST_RATE)

        # Economic Order Quantity (EOQ) formula
        eoq = np.sqrt((2 * annual_demand * DEFAULT_ORDER_COST) / holding_cost)

        # Safety stock: Z * std_dev * sqrt(lead_time)
        safety_stock = z_score * demand_std * np.sqrt(AVG_LEAD_TIME_DAYS)
        reorder_point = (demand_mean * AVG_LEAD_TIME_DAYS) + safety_stock

        # Coefficient of Variation (CV) for XYZ classification
        cv = demand_std / demand_mean if demand_mean > 0 else 0.0

        # Total value of inventory
        total_value = current_stock * unit_cost
        annual_consumption_value = annual_demand * unit_cost

        # Risk Classification
        if current_stock < reorder_point * 0.5:
            risk = "STOCKOUT_RISK"
        elif current_stock > reorder_point * 2.5:
            risk = "OVERSTOCK_RISK"
        else:
            risk = "HEALTHY"

        sku_stats.append({
            'sku': sku,
            'current_stock': int(round(current_stock)),
            'unit_cost': round(unit_cost, 2),
            'total_stock_value': round(total_value, 2),
            'annual_consumption_value': round(annual_consumption_value, 2),
            'daily_demand_mean': round(demand_mean, 1),
            'demand_std': round(demand_std, 1),
            'cv': round(cv, 2),
            'reorder_point': round(reorder_point, 1),
            'safety_stock': round(safety_stock, 1),
            'eoq': int(round(eoq)),
            'risk_status': risk
        })

    pos_df = pd.DataFrame(sku_stats)
    if pos_df.empty:
        return pos_df

    # Second pass: ABC Classification (by Annual Consumption Value Pareto 80/15/5)
    pos_df = pos_df.sort_values('annual_consumption_value', ascending=False).reset_index(drop=True)
    pos_df['cumulative_value'] = pos_df['annual_consumption_value'].cumsum()
    total_revenue = pos_df['annual_consumption_value'].sum()
    pos_df['cum_pct'] = (pos_df['cumulative_value'] / total_revenue) if total_revenue > 0 else 0.0

    def assign_abc(cum_pct):
        if cum_pct <= 0.80:
            return 'A'
        elif cum_pct <= 0.95:
            return 'B'
        return 'C'

    pos_df['abc_class'] = pos_df['cum_pct'].apply(assign_abc)

    # XYZ Classification (by Demand Predictability / Volatility CV)
    def assign_xyz(cv):
        if cv < 0.25:
            return 'X'  # Very stable, high predictability
        elif cv < 0.50:
            return 'Y'  # Moderate volatility
        return 'Z'      # Highly volatile, lumpy demand

    pos_df['xyz_class'] = pos_df['cv'].apply(assign_xyz)
    pos_df['segment'] = pos_df['abc_class'] + pos_df['xyz_class']

    return pos_df.drop(columns=['cumulative_value', 'cum_pct'])


if __name__ == "__main__":
    positions = compute_inventory_positions()
    print("=== MULTI-ECHELON INVENTORY & ABC/XYZ SEGMENTATION ===")
    print(positions[['sku', 'abc_class', 'xyz_class', 'segment', 'risk_status', 'eoq']].head(10))