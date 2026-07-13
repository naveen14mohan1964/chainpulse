"""
Unified Supply Chain Event Schema
Every event from ERP, Supplier, and Logistics domains is normalized into this shape.
"""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import uuid


@dataclass
class SupplyChainEvent:
    domain: str          # "erp" | "supplier" | "logistics"
    event_type: str      # e.g. "demand_record", "delivery_update", "shipment_status"
    timestamp: str        # ISO 8601
    entity_id: str         # SKU / supplier_id / shipment_id
    payload: dict         # domain-specific fields
    metadata: dict         # source, schema_version, ingested_at

    @staticmethod
    def create(domain, event_type, entity_id, payload):
        return SupplyChainEvent(
            domain=domain,
            event_type=event_type,
            timestamp=datetime.now(timezone.utc).isoformat(),
            entity_id=entity_id,
            payload=payload,
            metadata={
                "event_id": str(uuid.uuid4()),
                "schema_version": "1.0",
                "ingested_at": datetime.now(timezone.utc).isoformat()
            }
        )

    def to_dict(self):
        return asdict(self)