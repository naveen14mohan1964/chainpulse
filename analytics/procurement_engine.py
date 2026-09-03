"""
Automated Procurement & Purchase Order (PO) Lifecycle Engine
Generates recommended purchase orders, optimizes batch replenishment quantities,
and manages the procurement workflow lifecycle.
"""
import sys
import os
import pandas as pd
from datetime import datetime, timezone
import uuid

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from analytics.inventory_analytics import compute_inventory_positions
from analytics.supplier_analytics import compute_supplier_risk


def generate_recommended_purchase_orders() -> pd.DataFrame:
    """
    Evaluates current inventory positions against dynamic reorder points
    and generates automated purchase orders for all items requiring replenishment.
    """
    positions = compute_inventory_positions()
    if positions.empty:
        return pd.DataFrame()

    suppliers = compute_supplier_risk()
    # Rank suppliers by reliability (best first)
    best_suppliers = suppliers.sort_values('risk_index', ascending=True)['supplier_id'].tolist() if not suppliers.empty else ["SUP-001"]

    pos_at_risk = positions[positions['current_stock'] <= positions['reorder_point']].copy()
    if pos_at_risk.empty:
        # Fallback to lowest stock items for demonstration
        pos_at_risk = positions.sort_values('current_stock').head(5).copy()

    orders = []
    for idx, row in pos_at_risk.iterrows():
        sku = str(row['sku'])
        current_stock = float(row.get('current_stock', 0))
        reorder_point = float(row.get('reorder_point', 100))
        safety_stock = float(row.get('safety_stock', 50))
        eoq = float(row.get('eoq', 150))
        unit_cost = float(row.get('unit_cost', 100.0))
        if pd.isna(unit_cost) or unit_cost <= 0:
            unit_cost = 100.0

        deficit = max(0.0, reorder_point - current_stock)
        recommended_qty = int(max(eoq, deficit + safety_stock, 10.0))
        total_value = float(recommended_qty * unit_cost)

        # Robust deterministic supplier index
        try:
            digits = ''.join(c for c in sku if c.isdigit())
            sup_idx = int(digits) % len(best_suppliers) if digits else (idx % len(best_suppliers))
        except Exception:
            sup_idx = idx % len(best_suppliers)
        assigned_sup = best_suppliers[sup_idx]

        orders.append({
            'po_number': f"PO-2026-{abs(hash(sku)) % 10000:04d}",
            'sku': sku,
            'assigned_supplier': assigned_sup,
            'current_stock': int(round(current_stock)),
            'reorder_point': round(reorder_point, 1),
            'safety_stock': round(safety_stock, 1),
            'order_quantity': recommended_qty,
            'unit_cost_inr': round(unit_cost, 2),
            'total_po_value_inr': round(total_value, 2),
            'priority': 'URGENT' if row.get('risk_status') == 'STOCKOUT_RISK' else 'NORMAL',
            'status': 'PENDING_APPROVAL',
            'created_at': datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        })

    return pd.DataFrame(orders)


def generate_po_invoice_text(po_record: dict) -> str:
    """Generates a formal purchase order invoice document."""
    return f"""================================================================================
                    CHAINPULSE SCM ENTERPRISE PROCUREMENT
                          PURCHASE ORDER MANIFEST
================================================================================
PO NUMBER:          {po_record.get('po_number')}
DATE ISSUED:        {po_record.get('created_at')}
STATUS:             {po_record.get('status')}
PRIORITY LEVEL:     {po_record.get('priority')}

--------------------------------------------------------------------------------
VENDOR / SUPPLIER DETAILS:
Supplier ID:        {po_record.get('assigned_supplier')}
Delivery Terms:     FOB Destination / Net 30
Standard Lead Time: 7 Business Days

ITEM REPLENISHMENT SPECIFICATIONS:
SKU Identifier:     {po_record.get('sku')}
Current On-Hand:    {po_record.get('current_stock')} Units
Reorder Point (ROP):{po_record.get('reorder_point')} Units
Safety Buffer:      {po_record.get('safety_stock')} Units

ORDER QUANTITY:     {po_record.get('order_quantity'):,} Units
UNIT PRICE:         ₹{po_record.get('unit_cost_inr'):,.2f}
TOTAL ORDER VALUE:  ₹{po_record.get('total_po_value_inr'):,.2f}

--------------------------------------------------------------------------------
AUTHORIZATION:
Authorized By:      Chief Supply Chain Officer (CSCO)
System Engine:      ChainPulse MEIO & Cognitive Procurement Core
================================================================================
"""


if __name__ == "__main__":
    pos = generate_recommended_purchase_orders()
    print("=== AUTOMATED PURCHASE ORDERS GENERATED ===")
    print(pos[['po_number', 'sku', 'assigned_supplier', 'order_quantity', 'total_po_value_inr', 'priority']])
