# 📅 Impact pSiddhi 3.0 — Week 10 Midterm Deliverable Report

**Program:** Impact pSiddhi — pSiddhi-2026-01 · Semester 4 · Capstone  
**Topic ID:** S4-I-03 — Intelligent Supply Chain Management System  
**Topic Title:** ChainPulse: Intelligent Multi-Domain Supply Chain Management  
**Candidate Name:** Naveenkumar Mohankumar  
**Candidate ID:** P441  
**Submission Date:** End of Week 10  
**Budget Status:** ₹0.00 / ₹2,500 Ceiling (100% Free Tier Compliant)  

---

## 1. Midterm Deliverables Checklist (Evaluation Criteria Compliance)

| Week 10 Expected Deliverable | Status | Evidence & Module Reference |
| :--- | :--- | :--- |
| **Data integration operational for $\ge 2$ domains** | ✅ **Completed (3 Domains)** | `connectors/erp_connector.py`, `connectors/supplier_connector.py`, `connectors/logistics_connector.py`, `data/schema.py`, `data/storage.py` |
| **Analytics processing pipeline live** | ✅ **Completed** | `analytics/demand_analytics.py`, `analytics/inventory_analytics.py`, `analytics/supplier_analytics.py`, `analytics/logistics_analytics.py` |
| **Web interface with $\ge 2$ functional screens** | ✅ **Completed (4 Screens)** | `app/screens/demand_screen.py`, `app/screens/inventory_screen.py`, `app/screens/supplier_screen.py`, `app/screens/insight_screen.py` |
| **Initial AI optimization for $\ge 1$ dimension** | ✅ **Completed (3 Scenarios)** | `ai/demand_ai.py`, `ai/inventory_ai.py`, `ai/supplier_ai.py`, `ai/gemini_client.py` |
| **Unit tests passing** | ✅ **Completed** | 27 automated tests passing with **88% coverage** (`tests/`) |
| **Mid-term documentation on Moodle** | ✅ **Completed** | Architecture specification, QA strategy, Budget report in `docs/` |

---

## 2. Technical Architecture & Ingestion Milestones

1. **Multi-Domain Ingestion**: Ingested 90-day simulated datasets across:
   - **ERP Domain**: 20 SKUs, daily demand, inventory positions, unit costs.
   - **Supplier Domain**: 10 suppliers, lead times, on-time delivery rates, reliability drift.
   - **Logistics Domain**: 5 primary shipping lanes, transit statuses, delay accumulation.
2. **Canonical Schema**: Implemented `SupplyChainEvent` dataclass with UUID tracking and ISO 8601 timestamps stored in indexed SQLite database (`chainpulse.db`).
3. **Analytics Pipeline**: Automated computation of 7-day rolling moving averages, statistical spike alerts ($>1.8\sigma$), safety stocks ($Z=1.65$), reorder points, and supplier composite risk ratings.

---

## 3. Initial AI Optimization Implementation

Embedded **Google AI Studio (Gemini 2.5 Flash Free Tier)** with fallback resilience for:
- Demand surge analysis and procurement alerts.
- SKU-level replenishment recommendations.
- Vendor risk index evaluation and mitigation plans.

---

## 4. Next Steps for Week 17 Final Capstone Delivery
- Finalize Azure App Service F1 deployment and continuous integration via GitHub Actions.
- Complete full end-to-end user scenario testing and live demo recordings.
- Submit final code package and Moodle portfolio documentation.
