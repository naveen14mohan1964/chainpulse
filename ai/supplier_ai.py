"""
AI Scenario 3: Supplier Risk Narrative & Mitigation Actions
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from ai.gemini_client import generate
from analytics.supplier_analytics import compute_supplier_risk


def generate_supplier_narrative():
    risk = compute_supplier_risk()
    top_risk = risk.head(5)
    declining = risk[risk['trend'] == 'DECLINING']

    data_summary = top_risk.to_string(index=False)

    prompt = f"""You are a supplier risk analyst. Here is the current supplier risk index data
(higher risk_index = riskier), for the 5 highest-risk suppliers:

{data_summary}

Suppliers showing a DECLINING reliability trend: {len(declining)} of {len(risk)} total suppliers

Write a supplier risk narrative (max 130 words) covering:
1. Which supplier(s) need immediate relationship management attention and why
2. What the on_time_rate and lead_time_variance numbers specifically indicate
3. One concrete mitigation action per top-risk supplier

Reference actual supplier IDs and numbers. No generic advice."""

    narrative = generate(prompt)
    return {
        "narrative": narrative,
        "declining_count": len(declining),
        "supporting_data": top_risk.to_dict('records')
    }


if __name__ == "__main__":
    result = generate_supplier_narrative()
    print("=== SUPPLIER RISK NARRATIVE ===\n")
    print(result['narrative'])
    print(f"\n({result['declining_count']} suppliers declining)")