"""
ERP Mock Connector — simulates demand history, purchase orders, item master data
"""
import sys, os, random
from datetime import datetime, timedelta, timezone
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from data.schema import SupplyChainEvent

SKUS = [f"SKU-{i:04d}" for i in range(1, 21)]  # 20 SKUs

def generate_erp_events(days=90):
    events = []
    base_date = datetime.now(timezone.utc) - timedelta(days=days)
    for day in range(days):
        date = base_date + timedelta(days=day)
        for sku in SKUS:
            base_demand = random.randint(20, 100)
            # inject occasional demand spikes
            if random.random() < 0.05:
                base_demand *= random.uniform(2, 3.5)
            payload = {
                "sku": sku,
                "date": date.strftime("%Y-%m-%d"),
                "units_demanded": round(base_demand),
                "units_on_hand": round(base_demand * random.uniform(4, 12)),
                "unit_cost": round(random.uniform(5, 500), 2)
            }
            events.append(SupplyChainEvent.create("erp", "demand_record", sku, payload))
    return events

if __name__ == "__main__":
    evs = generate_erp_events()
    print(f"Generated {len(evs)} ERP events")
    print(evs[0].to_dict())