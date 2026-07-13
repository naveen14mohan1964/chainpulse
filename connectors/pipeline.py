"""
Integration Pipeline — ingests all 3 domains into the unified SQLite store
(Equivalent role to Apache Camel: schema enforcement + multi-source consolidation)
"""
import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from data.storage import init_db, store_events, get_event_count
from connectors.erp_connector import generate_erp_events
from connectors.supplier_connector import generate_supplier_events
from connectors.logistics_connector import generate_logistics_events


def run_pipeline(days=90):
    print("Initializing unified event store...")
    init_db()

    print("Ingesting ERP domain...")
    erp_events = generate_erp_events(days)
    n1 = store_events(erp_events)
    print(f"  -> {n1} ERP events stored")

    print("Ingesting Supplier domain...")
    supplier_events = generate_supplier_events(days)
    n2 = store_events(supplier_events)
    print(f"  -> {n2} Supplier events stored")

    print("Ingesting Logistics domain...")
    logistics_events = generate_logistics_events(days)
    n3 = store_events(logistics_events)
    print(f"  -> {n3} Logistics events stored")

    print("\nPipeline complete. Event counts by domain:")
    print(get_event_count())


if __name__ == "__main__":
    run_pipeline()