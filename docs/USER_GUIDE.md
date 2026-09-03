# 📖 ChainPulse User & Operations Manual

**Topic:** S4-I-03 — Intelligent Supply Chain Management System  
**Audience:** Supply Chain Operations Managers, Inventory Planners, Logistics Analysts  
**Author:** Naveenkumar Mohankumar (P441)

---

## 1. Getting Started & User Authentication

### 🔐 Accessing the System
When you open ChainPulse in your browser, you are greeted by the **Secure Sign-In Portal**.

#### Predefined Roles & Demo Credentials:
| Username | Password | User Name | Role |
| :--- | :--- | :--- | :--- |
| **`admin`** | `psiog2026` | Naveenkumar Mohankumar | Chief Supply Chain Officer (Admin) |
| **`planner`** | `planner123` | Priya Sharma | Senior Demand & Inventory Planner |
| **`analyst`** | `analyst123` | Rahul Verma | Logistics & Supplier Risk Analyst |

> **⚡ 1-Click Quick Demo Login:** For rapid testing, click any of the 3 quick-login buttons on the login card to sign in instantly without typing!

Once authenticated, your user profile appears in the left sidebar along with a **"Log Out"** button.

---

## 2. Operational Screens Walkthrough

### 📈 Screen 1: Demand Signal Dashboard
**Purpose:** Real-time visibility into SKU demand shifts, sudden spikes, and consumption velocity.

### 📦 Screen 2: Inventory Position Board
**Purpose:** SKU-level inventory optimization, safety stock management, and stockout prevention.

### 🚚 Screen 3: Supplier & Logistics Tracker
**Purpose:** Continuous vendor reliability monitoring, lead time volatility analysis, and freight corridor bottleneck tracking.

### 🤖 Screen 4: AI Insight Hub & Strategic Copilot
**Purpose:** Multi-domain AI optimization synthesis powered by Gemini 2.5 Flash.
- **Scenario 1:** Demand Spike Optimization & Procurement Alerts
- **Scenario 2:** Inventory Risk & Reorder Directives
- **Scenario 3:** Supplier Disruption Mitigation Plan
- **What-If Stress Testing Simulator (Tab 4):** Live slider simulation of demand surges and lead time bottlenecks.
- **Interactive AI Copilot (Tab 5):** Conversational assistant answering ad-hoc operational questions grounded in live telemetry.

### 📥 Screen 5: Live Telemetry Ingestion & Manual Entry Hub
**Purpose:** Enables operators and planners to input live events directly or upload bulk datasets into the canonical SQLite database.
- **Tab 1 (ERP Demand):** Input SKU, event date, daily units demanded, stock on hand, and unit cost.
- **Tab 2 (Supplier Performance):** Input Supplier ID, lead time days, on-time status, fulfillment rate, and reliability score.
- **Tab 3 (Logistics Status):** Input Corridor Lane, shipment ID, transit status (`in_transit`, `delivered`, `delayed`, `customs_hold`), and delay days.
- **Tab 4 (Bulk CSV Upload):** Drag-and-drop external ERP exports or spreadsheets to batch-ingest hundreds of events in seconds.
- **Tab 5 (Audit Log Explorer):** Real-time inspection of recent rows committed to the canonical event store.

**Key Components:**
- **Scenario 1: Demand Spike Optimization**: Actionable executive narrative detailing which SKUs need emergency procurement intervention.
- **Scenario 2: Inventory Risk & Replenishment Directives**: Prescriptive guidance ranking at-risk SKUs by urgency and providing exact buffer replenishment quantities.
- **Scenario 3: Supplier Disruption Mitigation Plan**: Vendor relationship management directives, dual-sourcing triggers, and mitigation steps.
- **Export Actions**:
  - `Download Operations Executive Brief (.txt)`: Formatted text briefing for weekly operational meetings.
  - `Download Structured JSON Telemetry (.json)`: Structured payload for integration with downstream enterprise ERPs.
