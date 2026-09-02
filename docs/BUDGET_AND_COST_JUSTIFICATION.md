# 💵 ChainPulse Budget & Cost Justification Document

**Topic:** S4-I-03 — Intelligent Supply Chain Management System  
**Program:** Impact pSiddhi 3.0 · Capstone  
**Budget Ceiling:** ₹2,500 per participant (FIXED — Non-negotiable)  
**Actual Project Expenditure:** **₹0.00 (100% Free Tier Compliant)**  
**Author:** Naveenkumar Mohankumar (P441)

---

## 1. Budget Executive Summary

The RFP sets a non-negotiable budget ceiling of **₹2,500**. Any proposal exceeding this ceiling will be automatically rejected. 

**ChainPulse has been engineered from the ground up to operate at ₹0.00 expenditure**, maximizing enterprise-grade free tiers and open-source software (OSS) tooling across compute, AI inference, database storage, and web presentation.

---

## 2. Comprehensive Tool Justification & Tier Breakdown

| Component | Tool / Platform | Category / Role | Free Tier Allowance | License / Commercial Model | Incurred Cost |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **AI Inference Engine** | **Google AI Studio (Gemini 2.5 Flash)** | Primary AI LLM for narrative generation & risk directives | • 15 Requests / Minute (RPM)<br>• 1,500 Requests / Day (RPD)<br>• 1 Million Tokens / Minute | Free Tier API Key | **₹0.00** |
| **Local Offline AI** | **Deterministic Heuristic Engine / Ollama** | Offline AI synthesis, CI test execution, and zero-downtime fallback | Local compute / Offline execution | Open Source (MIT) | **₹0.00** |
| **Cloud Web Hosting** | **Azure App Service (Linux)** | Deployment of Streamlit web application | **F1 Free Tier** (1 GB RAM, 60 CPU minutes/day, 1 GB storage) | Microsoft Azure Free Tier | **₹0.00** |
| **Serverless Compute** | **Azure Functions** | Integration pipeline & scheduled analytics triggers | **1,000,000 free executions/month** | Microsoft Azure Free Tier | **₹0.00** |
| **Event Store / DB** | **SQLite (chainpulse.db)** | Canonical event storage & domain indexing | Embedded local file, zero cloud DB charges | Public Domain | **₹0.00** |
| **Web Dashboard** | **Streamlit Framework** | Operational user interface & visualizations | Unlimited local / cloud runtime | Apache 2.0 (Open Source) | **₹0.00** |
| **Analytics Engine** | **Pandas, NumPy, Plotly** | Time-series modeling & chart rendering | Unlimited local / cloud runtime | BSD / MIT (Open Source) | **₹0.00** |
| **CI/CD & Testing** | **GitHub Actions + Pytest** | Automated continuous integration & QA test runs | 2,000 CI/CD minutes / month | GitHub Student / Public Free Tier | **₹0.00** |
| **Total Project Cost** | | | **Ceiling: ₹2,500.00** | | **₹0.00** |

---

## 3. Cost Control & Quota Management Strategies

To ensure zero risk of accidental billings or quota exhaustion:

1. **Free Tier Strict Pinning**:
   - The Azure deployment ARM template (`azure-deploy.json`) explicitly pins the App Service Plan SKU to `"F1"` (Free). Azure will never bill on F1 tier instances.
2. **AI Quota Guardrails**:
   - ChainPulse employs session caching (`st.session_state`) in Streamlit so AI generation is triggered only upon user request or data change rather than on every page interaction.
   - Dual-mode execution switches automatically to the local heuristic engine if API rate limits or network issues arise.
3. **Embedded Storage**:
   - Using embedded SQLite rather than cloud-managed relational databases (e.g. Azure SQL or Cosmos DB) eliminates database compute and hourly vCore charges.

---

## 4. Scalability & Commercial Production Economics

If deployed at enterprise scale across Psiog Digital's supply chain network (e.g., 5,000 SKUs and 200 suppliers):

- **Azure Basic Tier B1**: ~$13/month (~₹1,080/month) for continuous compute.
- **Gemini Flash Pay-as-you-go**: ~$0.075 per 1M input tokens (~₹6.20 per 1M tokens), costing less than ₹150/month for 50,000 monthly operational queries.
- **Total Enterprise Production Footprint**: Under ₹1,500/month, delivering unmatched ROI compared to legacy commercial SCM platforms costing thousands of dollars per month.
