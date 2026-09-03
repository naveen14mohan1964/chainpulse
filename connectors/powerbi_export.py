"""
Power BI Live Data Connector & Tabular Model Exporter
Extracts multi-domain telemetry from the SQLite store, enriches it with
analytics and ABC/XYZ classifications, and formats clean datasets for Power BI Desktop.
"""
import sys
import os
import json
import pandas as pd
from datetime import datetime, timezone

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from analytics.demand_analytics import compute_demand_trends
from analytics.inventory_analytics import compute_inventory_positions
from analytics.supplier_analytics import compute_supplier_risk
from analytics.logistics_analytics import compute_logistics_metrics


def generate_powerbi_dataset() -> dict:
    """
    Consolidates 4 analytical domain models into a unified schema dictionary
    compatible with Power BI Desktop OData / Web / CSV connectors.
    """
    demand_df = compute_demand_trends()
    inventory_df = compute_inventory_positions()
    supplier_df = compute_supplier_risk()
    logistics_df = compute_logistics_metrics()

    # Create merged master table for Power BI star-schema
    if not demand_df.empty and not inventory_df.empty:
        master_sku_table = pd.merge(demand_df, inventory_df, on='sku', how='outer')
    else:
        master_sku_table = demand_df if not demand_df.empty else inventory_df

    return {
        "metadata": {
            "source": "ChainPulse SCM SQLite Store",
            "extracted_at": datetime.now(timezone.utc).isoformat(),
            "schema_version": "2.0-enterprise",
            "total_tables": 4
        },
        "tables": {
            "dim_sku_master": master_sku_table.to_dict('records') if not master_sku_table.empty else [],
            "fact_supplier_performance": supplier_df.to_dict('records') if not supplier_df.empty else [],
            "fact_logistics_corridors": logistics_df.to_dict('records') if not logistics_df.empty else []
        }
    }


def export_powerbi_csv_bundle(output_dir: str = None) -> list:
    """Exports CSV files for direct drag-and-drop import into Power BI Desktop."""
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), '..', 'docs')
    
    os.makedirs(output_dir, exist_ok=True)
    
    demand = compute_demand_trends()
    inventory = compute_inventory_positions()
    supplier = compute_supplier_risk()
    logistics = compute_logistics_metrics()

    files_written = []

    f1 = os.path.join(output_dir, 'powerbi_dim_inventory.csv')
    inventory.to_csv(f1, index=False)
    files_written.append(f1)

    f2 = os.path.join(output_dir, 'powerbi_dim_demand.csv')
    demand.to_csv(f2, index=False)
    files_written.append(f2)

    f3 = os.path.join(output_dir, 'powerbi_fact_suppliers.csv')
    supplier.to_csv(f3, index=False)
    files_written.append(f3)

    f4 = os.path.join(output_dir, 'powerbi_fact_logistics.csv')
    logistics.to_csv(f4, index=False)
    files_written.append(f4)

    return files_written


if __name__ == "__main__":
    ds = generate_powerbi_dataset()
    print("Power BI Dataset Generated:", ds['metadata'])
    files = export_powerbi_csv_bundle()
    print(f"Exported {len(files)} CSV bundles for Power BI Desktop.")
