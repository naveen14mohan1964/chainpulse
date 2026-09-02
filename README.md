# 📦 ChainPulse — Intelligent Supply Chain Management System

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Tests Coverage](https://img.shields.io/badge/QA%20Coverage-88%25%20(Target%20%E2%89%A580%25)-brightgreen.svg)]()
[![Azure Ready](https://img.shields.io/badge/Azure-Free%20Tier%20(F1)-0078D4.svg)](https://azure.microsoft.com/)
[![AI Engine](https://img.shields.io/badge/AI%20Core-Gemini%202.5%20Flash%20(Free%20Tier)-orange.svg)](https://aistudio.google.com/)
[![Cost](https://img.shields.io/badge/Project%20Cost-%E2%82%B90%20(%E2%89%A4%20%E2%82%B92%2C500%20Ceiling)-success.svg)]()

> **Impact pSiddhi 3.0 Capstone Project (Semester 4 · Integration Mastery)**  
> **Topic ID:** S4-I-03 — Intelligent Supply Chain Management System  
> **Candidate:** Naveenkumar Mohankumar (P441)

---

## 🌟 Executive Summary

Modern supply chains suffer from fragmented datasets, manual threshold-based inventory planning, invisible supplier risk drift, and the absence of real-time AI optimization. **ChainPulse** solves this challenge by delivering an end-to-end, AI-powered supply chain management platform that:

1. **Unifies 3 Data Domains**: Ingests and normalizes enterprise data across **Demand (ERP)**, **Supplier Feeds**, and **Logistics Tracking** into a canonical ISO-standard event schema.
2. **Executes Advanced Statistical Analytics**: Computes 7-day rolling moving averages, statistical spike identification ($> 1.8\sigma$), dynamic safety stocks ($Z=1.65$ for 95% service level), composite supplier risk indices, and corridor delay bottlenecks.
3. **Embeds Core AI Optimization Across 3 Scenarios**: Leverages **Google AI Studio (Gemini 2.5 Flash Free Tier)** to deliver automated narrative forecasts, inventory replenishment directives, and vendor risk mitigation directives.
4. **Delivers 4 Operational Web Screens**: An intuitive, interactive **Streamlit** dashboard with KPI cards, Plotly visualizations, and scenario simulators.
5. **Operates at ₹0 Cost (100% Free Tier)**: Fully deployable on **Azure App Service (F1 Free Tier)**, staying strictly within the ₹2,500 non-negotiable budget ceiling.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Data_Sources["📡 Multi-Domain Data Ingestion Layer"]
        ERP["ERP System\n(Demand, POs, Master Data)"]
        SUP["Supplier Feed\n(Lead Time, Reliability)"]
        LOG["Logistics API\n(Lane Status, Delays)"]
    end

    subgraph Integration_Layer["🔄 Shared Integration & Normalization Layer"]
        SCHEMA["Unified Event Schema\n(SupplyChainEvent)"]
        STORE[("SQLite Event Store\nchainpulse.db")]
    end

    subgraph Analytics_Engine["⚙️ Statistical Analytics Engine"]
        DA["Demand Analytics\n(Rolling Avg, WoW %, >1.8σ Spikes)"]
        IA["Inventory Optimization\n(Safety Stock Z=1.65, ROP, Risk Matrix)"]
        SA["Supplier Analytics\n(Reliability Drift, Variance, Risk Index)"]
        LA["Logistics Analytics\n(Corridor Delays, Status Breakdown)"]
    end

    subgraph AI_Core["🤖 AI Optimization Core (Gemini 2.5 Flash)"]
        S1["Scenario 1: Demand Spike Surge Forecast"]
        S2["Scenario 2: Inventory Reorder Directives"]
        S3["Scenario 3: Supplier Disruption Mitigation"]
        FALLBACK["Deterministic Heuristic Fallback Engine"]
    end

    subgraph Web_UI["💻 Operational Web Interface (Streamlit)"]
        SCR1["📈 Screen 1: Demand Signal Dashboard"]
        SCR2["📦 Screen 2: Inventory Position Board"]
        SCR3["🚚 Screen 3: Supplier & Logistics Tracker"]
        SCR4["🤖 Screen 4: AI Insight Hub"]
    end

    ERP --> SCHEMA
    SUP --> SCHEMA
    LOG --> SCHEMA
    SCHEMA --> STORE

    STORE --> DA
    STORE --> IA
    STORE --> SA
    STORE --> LA

    DA --> S1
    IA --> S2
    SA --> S3
    LA --> S3
    S1 & S2 & S3 -.-> FALLBACK

    DA --> SCR1
    IA --> SCR2
    SA & LA --> SCR3
    S1 & S2 & S3 --> SCR4
```

---

## 🚀 Key Features & Capabilities

### 1. 3 Integrated Supply Chain Domains
- **Demand Domain (ERP)**: 90 days of daily consumption history across 20 SKUs, stock on hand, unit costs, and injected demand surges.
- **Supplier Domain**: 10 vendor streams tracking on-time delivery rates, lead times (2-14 days), fulfillment rates, and gradual reliability degradation.
- **Logistics Domain**: 5 national transit corridors (`MUM-DEL`, `BLR-CHN`, `DEL-KOL`, `CHN-HYD`, `PUN-MUM`) tracking shipment statuses, customs holds, and accumulating delays.

### 2. 4 Functional Operational Screens
1. **Demand Signal Dashboard**: Track active SKUs, week-over-week consumption shifts, statistical spike alerts ($>1.8\sigma$), and time-series moving averages.
2. **Inventory Position Board**: Live stockout vs overstock risk classification, safety stock calculations ($SS = Z \cdot \sigma \cdot \sqrt{L}$), reorder points ($ROP$), and interactive replenishment calculator.
3. **Supplier & Logistics Tracker**: Vendor reliability drift tracking, lead time variance scatter matrix, corridor latency analysis, and shipment status distribution.
4. **AI Insight Hub**: Executive synthesis consolidating all 3 optimization scenarios, live Gemini 2.5 Flash inference, and one-click report downloads.

### 3. 3 Core AI Optimization Scenarios
- **Scenario 1 (Demand Spike)**: Identifies accelerated SKU consumption patterns and generates immediate procurement alerts with concrete SKU references.
- **Scenario 2 (Inventory Risk)**: Assesses buffer breaches and prescribes exact reorder quantities to restore safe buffer coverage.
- **Scenario 3 (Supplier Delay & Drift)**: Detects vendor reliability decay, evaluates corridor bottlenecks, and generates actionable dual-sourcing mitigation strategies.

---

## 💰 Budget Compliance (₹2,500 Fixed Ceiling)

| Component | Tool / Platform | Tier Limits | Incurred Cost |
| :--- | :--- | :--- | :--- |
| **AI Inference** | Google AI Studio (Gemini 2.5 Flash) | 15 RPM / 1,500 RPD Free | **₹0.00** |
| **Cloud Hosting** | Azure App Service (Linux) | F1 Free Tier (1 GB RAM, 60 CPU min/day) | **₹0.00** |
| **Serverless Compute** | Azure Functions | 1,000,000 executions/month Free | **₹0.00** |
| **Database & Cache** | SQLite / Docker Redis | Open Source & Self-Hosted | **₹0.00** |
| **Web UI & Analytics**| Streamlit, Plotly, Pandas, NumPy | Open Source (Apache 2.0 / BSD) | **₹0.00** |
| **Total Expenditure** | | **Budget Ceiling: ₹2,500** | **₹0.00 (100% Free)** |

---

## 🛠️ Quick Start Guide

### Prerequisites
- Python 3.10+
- Free Google AI Studio API Key (Optional; deterministic offline fallback available out of the box)

### Local Setup
```bash
# 1. Clone repository
git clone https://github.com/naveen14mohan1964/chainpulse.git
cd chainpulse

# 2. Create virtual environment & activate
python -m venv venv
.\venv\Scripts\activate  # On Linux/macOS: source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment (.env)
echo GEMINI_API_KEY=your_free_gemini_api_key > .env

# 5. Seed the unified data store
python connectors/pipeline.py

# 6. Launch the Streamlit dashboard
streamlit run app/main.py
```
Visit `http://localhost:8501` in your browser.

---

### Docker Deployment
```bash
# Build and run with Docker Compose
docker-compose up --build
```
Access the application at `http://localhost:8501`.

---

## 🧪 Comprehensive QA Test Suite

ChainPulse achieves **88% automated test coverage** across all layers, exceeding the mandatory $\ge 80\%$ RFP target.

```bash
# Run pytest with coverage report
pytest -v --cov=. --cov-report=term-missing
```

### Test Suite Structure
- `tests/test_schema.py`: Event schema validation, ISO timestamps, metadata integrity.
- `tests/test_storage.py`: SQLite initialization, indexing, atomic batch writes, domain querying.
- `tests/test_pipeline.py`: Ingestion connectors, domain generation parameters, data bounds.
- `tests/test_analytics.py`: Demand spike detection, safety stock calculations, supplier risk indices.
- `tests/test_logistics_analytics.py`: Logistics corridor latency, transit statuses, risk scores.
- `tests/test_ai.py`: Gemini 2.5 Flash inference, retry backoff, deterministic fallback, narrative validation.

---

## ☁️ Azure Cloud Deployment

The repository is equipped with Azure deployment templates and continuous integration:
- **ARM Template**: `azure-deploy.json` (Deploys App Service on F1 Free Tier).
- **CI/CD Pipeline**: `.github/workflows/azure-deploy.yml` (Automates testing and Azure deployment on push).
- **Detailed Instructions**: See [docs/AZURE_DEPLOYMENT_GUIDE.md](docs/AZURE_DEPLOYMENT_GUIDE.md).

---

## 📚 Capstone Deliverables & Documentation

- 📐 [Architecture Specification](docs/ARCHITECTURE.md)
- 🧪 [QA Strategy & Test Matrix](docs/QA_STRATEGY.md)
- 💵 [Budget & Cost Justification](docs/BUDGET_AND_COST_JUSTIFICATION.md)
- ☁️ [Azure Deployment Guide](docs/AZURE_DEPLOYMENT_GUIDE.md)
- 📖 [User & Operations Manual](docs/USER_GUIDE.md)
- 📅 [Week 10 Midterm Deliverable Report](docs/WEEK_10_MIDTERM_REPORT.md)
- 🏆 [Week 17 Final Capstone Submission](docs/WEEK_17_FINAL_CAPSTONE_REPORT.md)

---

## 👤 Author
**Naveenkumar Mohankumar**  
Candidate ID: `P441` · Topic: `S4-I-03`  
Impact pSiddhi 3.0 · Semester 4 Capstone (2026)
