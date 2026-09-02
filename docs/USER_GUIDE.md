# 📖 ChainPulse User & Operations Manual

**Topic:** S4-I-03 — Intelligent Supply Chain Management System  
**Audience:** Supply Chain Operations Managers, Inventory Planners, Logistics Analysts  
**Author:** Naveenkumar Mohankumar (P441)

---

## 1. Getting Started

### Launching the Application
1. Start the Streamlit application using `streamlit run app/main.py` or visit the hosted Azure URL.
2. The left sidebar presents:
   - **System Telemetry**: Displays total ingested events across ERP, Supplier, and Logistics domains.
   - **Data Refresh Trigger**: Allows on-demand re-ingestion of fresh multi-domain telemetry.
   - **Navigation Radio**: Provides one-click access across all 4 operational screens.

---

## 2. Operational Screens Walkthrough

### 📈 Screen 1: Demand Signal Dashboard
**Purpose:** Real-time visibility into SKU demand shifts, sudden spikes, and consumption velocity.

**Key Components:**
- **Top KPI Banners**:
  - `SKUs Monitored`: Total items active in ERP catalog (20 SKUs).
  - `Spikes Detected`: Count of SKUs exceeding the statistical $1.8\sigma$ threshold.
  - `Highest WoW Surge`: SKU exhibiting fastest week-over-week growth rate.
- **WoW Demand Growth Bar Chart**: Highlights surging items in red and stable items in blue.
- **Historical Demand Trajectory (Top 5 Movers)**: Time-series multi-line chart illustrating recent volume shifts.
- **Interactive SKU Deep Dive**: Dropdown to isolate any SKU, displaying its actual demand line, 7-day rolling average, and red dashed statistical spike threshold.

---

### 📦 Screen 2: Inventory Position Board
**Purpose:** SKU-level inventory optimization, safety stock management, and stockout prevention.

**Key Components:**
- **Top KPI Banners**:
  - `Healthy Positions`: SKUs with balanced inventory cover.
  - `Stockout Risk`: SKUs where on-hand inventory has breached critical safety thresholds.
  - `Overstock Risk`: SKUs with $>2.5\times$ Reorder Point, tying up unnecessary working capital.
- **Inventory Risk Breakdown (Donut Chart)**: Color-coded portfolio breakdown (Green = Healthy, Red = Stockout Risk, Yellow = Overstock).
- **Current Stock vs Reorder Point**: Grouped comparison bar chart comparing actual on-hand units against required reorder levels.
- **Interactive Replenishment Simulator**: Select any SKU to view its dynamic Safety Stock ($SS = 1.65 \times \sigma \times \sqrt{L}$) and calculated deficit. Receive automated purchase order batch recommendations.

---

### 🚚 Screen 3: Supplier & Logistics Tracker
**Purpose:** Continuous vendor reliability monitoring, lead time volatility analysis, and freight corridor bottleneck tracking.

**Key Components:**
- **Supplier Performance Analysis Tab**:
  - `Supplier Risk Index Ranking`: Horizontal ranking based on fulfillment, lead time stability, and reliability.
  - `Vendor Reliability Matrix (Scatter Plot)`: On-time delivery rate vs. lead time variance. Bubble size reflects overall composite risk.
- **Logistics Corridor Performance Tab**:
  - `Average Delay by Logistics Corridor`: Evaluates transit delays across key corridors (`MUM-DEL`, `BLR-CHN`, `DEL-KOL`, `CHN-HYD`, `PUN-MUM`).
  - `Shipment Status Distribution`: Donut chart tracking consignments categorized as Delivered, In Transit, Delayed, or Customs Hold.

---

### 🤖 Screen 4: AI Insight Hub
**Purpose:** Executive-level AI synthesis powered by Google AI Studio (Gemini 2.5 Flash Free Tier).

**Key Components:**
- **Scenario 1: Demand Spike Optimization**: Actionable executive narrative detailing which SKUs need emergency procurement intervention.
- **Scenario 2: Inventory Risk & Replenishment Directives**: Prescriptive guidance ranking at-risk SKUs by urgency and providing exact buffer replenishment quantities.
- **Scenario 3: Supplier Disruption Mitigation Plan**: Vendor relationship management directives, dual-sourcing triggers, and mitigation steps.
- **Export Actions**:
  - `Download Operations Executive Brief (.txt)`: Formatted text briefing for weekly operational meetings.
  - `Download Structured JSON Telemetry (.json)`: Structured payload for integration with downstream enterprise ERPs.
