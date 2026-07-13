"""
Logistics API Connector (mock) — shipment status, lane performance, delay events
"""
import sys, os, random
from datetime import datetime, timedelta, timezone
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from data.schema import SupplyChainEvent

LANES = [f"LANE-{a}-{b}" for a, b in
         [("MUM","DEL"), ("BLR","CHN"), ("DEL","KOL"), ("CHN","HYD"), ("PUN","MUM")]]

def generate_logistics_events(days=90):
    events = []
    base_date = datetime.now(timezone.utc) - timedelta(days=days)
    lane_delay_trend = {l: 0 for l in LANES}

    for day in range(days):
        date = base_date + timedelta(days=day)
        for lane in LANES:
            # simulate accumulating delay on some lanes
            if random.random() < 0.03:
                lane_delay_trend[lane] += random.randint(1, 3)

            delay_days = max(0, lane_delay_trend[lane] + random.randint(-1, 1))
            payload = {
                "lane_id": lane,
                "date": date.strftime("%Y-%m-%d"),
                "shipment_id": f"SHP-{random.randint(10000,99999)}",
                "status": random.choice(["in_transit", "delivered", "delayed", "customs_hold"]),
                "delay_days": delay_days,
                "distance_km": random.randint(200, 2000)
            }
            events.append(SupplyChainEvent.create("logistics", "shipment_status", lane, payload))
    return events

if __name__ == "__main__":
    evs = generate_logistics_events()
    print(f"Generated {len(evs)} Logistics events")
    print(evs[0].to_dict())