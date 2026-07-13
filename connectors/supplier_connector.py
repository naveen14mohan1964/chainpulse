"""
Supplier Feed Connector — lead times, delivery reliability, order fulfillment rates
"""
import sys, os, random
from datetime import datetime, timedelta, timezone
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from data.schema import SupplyChainEvent

SUPPLIERS = [f"SUP-{i:03d}" for i in range(1, 11)]  # 10 suppliers

def generate_supplier_events(days=90):
    events = []
    base_date = datetime.now(timezone.utc) - timedelta(days=days)
    # give each supplier a baseline reliability that can drift
    reliability = {s: random.uniform(0.85, 0.99) for s in SUPPLIERS}

    for day in range(days):
        date = base_date + timedelta(days=day)
        for sup in SUPPLIERS:
            # simulate gradual reliability drift (some suppliers degrade)
            if random.random() < 0.02:
                reliability[sup] -= random.uniform(0.01, 0.05)
                reliability[sup] = max(0.4, reliability[sup])

            on_time = random.random() < reliability[sup]
            payload = {
                "supplier_id": sup,
                "date": date.strftime("%Y-%m-%d"),
                "lead_time_days": random.randint(2, 14),
                "on_time_delivery": on_time,
                "fulfillment_rate": round(random.uniform(0.7, 1.0), 3),
                "reliability_score": round(reliability[sup], 3)
            }
            events.append(SupplyChainEvent.create("supplier", "delivery_update", sup, payload))
    return events

if __name__ == "__main__":
    evs = generate_supplier_events()
    print(f"Generated {len(evs)} Supplier events")
    print(evs[0].to_dict())