# 📐 ChainPulse System Architecture Specification

**Topic:** S4-I-03 — Intelligent Supply Chain Management System  
**Program:** Impact pSiddhi 3.0 · Semester 4 Capstone  
**Author:** Naveenkumar Mohankumar (P441)

---

## 1. Architectural Overview

ChainPulse is structured into a 5-layer modular architecture designed for high cohesion, low coupling, zero deployment cost, and real-time operational visibility:

```mermaid
graph TD
    subgraph L1["1. Data Ingestion & Integration Layer"]
        ERP["ERP Connector\n(20 SKUs · 90 Days History)"]
        SUP["Supplier Feed Connector\n(10 Vendors · Drift Tracking)"]
        LOG["Logistics API Connector\n(5 Corridors · Latency & Holds)"]
        SCHEMA["Canonical Schema Transformer\n(SupplyChainEvent Model)"]
    end

    subgraph L2["2. Persistence & Event Store Layer"]
        DB[("Unified SQLite Store\n(chainpulse.db)\n• events table\n• domain & entity indexes")]
    end

    subgraph L3["3. Analytics & Statistical Modeling Engine"]
        DA["Demand Analytics\n• 7-Day Rolling Moving Avg\n• WoW Growth Rate\n• Spike Detection (>1.8σ)"]
        IA["Inventory Optimization\n• Safety Stock (Z=1.65)\n• Dynamic Reorder Point\n• Risk Classification"]
        SA["Supplier Analytics\n• Reliability Drift\n• Lead Time Variance\n• Composite Risk Index"]
        LA["Logistics Analytics\n• Corridor Latency\n• Delay Probability\n• Customs Hold Tracking"]
    end

    subgraph L4["4. AI Inference & Optimization Core"]
        GC["Gemini AI Client\n(Google AI Studio - Gemini 2.5 Flash Free Tier)"]
        DFE["Deterministic Heuristic Fallback Engine\n(Zero-Downtime / CI Test Mode)"]
        SC1["Scenario 1: Demand Surge Forecast"]
        SC2["Scenario 2: Inventory Replenishment Directive"]
        SC3["Scenario 3: Vendor Disruption Mitigation"]
    end

    subgraph L5["5. Presentation & Operational UI Layer"]
        UI1["Screen 1: Demand Signal Dashboard"]
        UI2["Screen 2: Inventory Position Board"]
        UI3["Screen 3: Supplier & Logistics Tracker"]
        UI4["Screen 4: AI Insight Hub"]
    end

    ERP & SUP & LOG --> SCHEMA --> DB
    DB --> DA & IA & SA & LA
    DA --> SC1
    IA --> SC2
    SA & LA --> SC3
    SC1 & SC2 & SC3 <--> GC
    GC -.-> DFE
    DA --> UI1
    IA --> UI2
    SA & LA --> UI3
    SC1 & SC2 & SC3 --> UI4
```

---

## 2. Unified Supply Chain Event Schema

To bridge disparate data formats from ERPs, spreadsheets, and logistics APIs without schema friction, all events are ingested through a canonical dataclass representation (`data/schema.py`):

```python
@dataclass
class SupplyChainEvent:
    domain: str          # "erp" | "supplier" | "logistics"
    event_type: str      # e.g., "demand_record", "delivery_update", "shipment_status"
    timestamp: str       # ISO 8601 UTC timestamp
    entity_id: str       # Canonical entity ID (e.g., "SKU-0001", "SUP-001", "LANE-MUM-DEL")
    payload: dict        # Domain-specific payload
    metadata: dict       # Event UUID, schema version, ingestion audit timestamp
```

### Domain Payloads:

| Domain | Event Type | Entity ID | Key Payload Attributes |
| :--- | :--- | :--- | :--- |
| `erp` | `demand_record` | SKU Code (`SKU-0001`) | `date`, `units_demanded`, `units_on_hand`, `unit_cost` |
| `supplier` | `delivery_update` | Supplier ID (`SUP-001`) | `date`, `lead_time_days`, `on_time_delivery`, `fulfillment_rate`, `reliability_score` |
| `logistics` | `shipment_status` | Lane ID (`LANE-MUM-DEL`) | `date`, `shipment_id`, `status`, `delay_days`, `distance_km` |

---

## 3. Mathematical & Statistical Modeling Formulations

### 3.1 Demand Spike Identification
For each SKU $i$, daily demand $D_{i,t}$ is evaluated over a 90-day window:
- **7-Day Rolling Moving Average**:
  $$\text{MA}_{7}(t) = \frac{1}{7}\sum_{k=0}^{6} D_{i,t-k}$$
- **Week-over-Week (WoW) Change**:
  $$\text{WoW \%} = \frac{\overline{D}_{\text{recent, 7d}} - \overline{D}_{\text{prior, 7d}}}{\overline{D}_{\text{prior, 7d}}} \times 100$$
- **Spike Detection Trigger**:
  $$\text{IsSpike}_i = \text{True} \iff \overline{D}_{\text{recent, 7d}} > \mu_{D_i} + 1.8 \cdot \sigma_{D_i}$$

### 3.2 Dynamic Inventory Optimization & Safety Stock
To prevent stockouts while optimizing working capital:
- **Safety Stock ($SS$)** for a 95% cycle service level ($Z = 1.65$) with average lead time $L_{\text{avg}} = 7$ days:
  $$SS_i = Z_{0.95} \times \sigma_{D_i} \times \sqrt{L_{\text{avg}}}$$
- **Reorder Point ($ROP$)**:
  $$ROP_i = (\mu_{D_i} \times L_{\text{avg}}) + SS_i$$
- **Risk State Classification**:
  $$\text{Risk Status} = \begin{cases} \text{STOCKOUT\_RISK}, & \text{if } I_{\text{current}} < 0.5 \times ROP_i \\ \text{OVERSTOCK\_RISK}, & \text{if } I_{\text{current}} > 2.5 \times ROP_i \\ \text{HEALTHY}, & \text{otherwise} \end{cases}$$

### 3.3 Supplier Composite Risk Index
Combines on-time reliability, lead time variability, and historical performance into a unified metric (0–100 scale):
$$\text{Risk Index}_s = \min\Big(100, (1 - \overline{OTD}_s) \times 50 + (\sigma_{L_s} \times 3) + (1 - \overline{R}_s) \times 30\Big)$$
- **Trend Detection**:
  $$\text{Trend}_s = \begin{cases} \text{DECLINING}, & \text{if } \overline{R}_{\text{recent, 15d}} < \overline{R}_{\text{prior, 15d}} - 0.03 \\ \text{STABLE}, & \text{otherwise} \end{cases}$$

---

## 4. AI Inference Architecture

- **Primary Engine**: Google AI Studio Gemini 2.5 Flash API (Free Tier).
- **Inference Strategy**: Context-grounded analytical prompting with structured statistical aggregates.
- **Resilience Layer**: Exponential backoff retry + deterministic heuristic fallback engine ensuring 100% test reliability and zero downtime during network or quota boundaries.
