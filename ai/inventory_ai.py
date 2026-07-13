"""
AI Scenario 2: Inventory Risk & Replenishment Recommendations
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from ai.gemini_client import generate
from analytics.inventory_analytics import compute_inventory_positions


def generate_inventory_recommendations():
    positions = compute_inventory_positions()
    at_risk = positions[positions['risk_status'] != 'HEALTHY'].sort_values(
        'current_stock')

    if len(at_risk) == 0:
        data_summary = "No SKUs currently at risk. All inventory levels healthy."
    else:
        data_summary = at_risk.to_string(index=False)

    prompt = f"""You are an inventory optimization analyst. Here is the current inventory risk data:

{data_summary}

Total SKUs analyzed: {len(positions)}
SKUs at risk: {len(at_risk)}

Write SKU-level replenishment recommendations (max 150 words) covering:
1. Urgency ranking of the at-risk SKUs (which to reorder first and why)
2. Specific reorder quantity guidance relative to their reorder points
3. Any pattern across the at-risk SKUs worth flagging to procurement

Reference actual SKU IDs and numbers from the data. No generic advice."""

    narrative = generate(prompt)
    return {
        "narrative": narrative,
        "at_risk_count": len(at_risk),
        "supporting_data": at_risk.to_dict('records')
    }


if __name__ == "__main__":
    result = generate_inventory_recommendations()
    print("=== INVENTORY RISK RECOMMENDATIONS ===\n")
    print(result['narrative'])
    print(f"\n({result['at_risk_count']} SKUs flagged)")