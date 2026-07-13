"""
AI Scenario 1: Demand Spike Forecast Narrative
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from ai.gemini_client import generate
from analytics.demand_analytics import compute_demand_trends


def generate_demand_narrative():
    trends = compute_demand_trends()
    top_movers = trends.sort_values('wow_change_pct', ascending=False).head(5)
    spikes = trends[trends['is_demand_spike'] == True]

    data_summary = top_movers[['sku', 'recent_avg_demand', 'wow_change_pct']].to_string(index=False)

    prompt = f"""You are a supply chain demand analyst. Based on this week-over-week demand data
for the top 5 fastest-moving SKUs:

{data_summary}

Number of SKUs showing statistical demand spikes: {len(spikes)}

Write a concise demand forecast narrative (max 120 words) for an operations manager covering:
1. Which SKUs need immediate procurement attention and why
2. Whether the pattern suggests a genuine trend or normal variance
3. One specific recommended action

Be specific and reference the actual SKU IDs and percentages given. No generic advice."""

    narrative = generate(prompt)
    return {
        "narrative": narrative,
        "supporting_data": top_movers.to_dict('records'),
        "spike_count": len(spikes)
    }


if __name__ == "__main__":
    result = generate_demand_narrative()
    print("=== DEMAND FORECAST NARRATIVE ===\n")
    print(result['narrative'])
    print(f"\n(Based on {result['spike_count']} detected spikes)")