# ☁️ ChainPulse Azure Cloud Deployment Guide

**Topic:** S4-I-03 — Intelligent Supply Chain Management System  
**Deployment Target:** Microsoft Azure App Service (Linux, Python 3.12, Free Tier F1)  
**Author:** Naveenkumar Mohankumar (P441)

---

## 1. Overview of Azure Deployment

ChainPulse is architected for zero-cost cloud deployment on **Azure App Service (F1 Free Tier)**. The application runs as a production Streamlit web service backed by a pre-seeded SQLite event store and integrates with Google AI Studio's Gemini 2.5 Flash API.

---

## 2. Prerequisites

1. Active Microsoft Azure account (Free Student or Standard subscription).
2. [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli) installed locally (`az` command).
3. Google AI Studio API key (`GEMINI_API_KEY`).

---

## 3. Option A: Deployment via ARM Template (Automated & Recommended)

The repository provides a complete Azure Resource Manager template (`azure-deploy.json`) that provisions the Free Tier App Service Plan and configures the Web App.

```bash
# 1. Log in to Azure
az login

# 2. Create an Azure Resource Group in your preferred region
az group create --name chainpulse-rg --location centralindia

# 3. Deploy the ARM template (Free Tier F1)
az deployment group create \
  --resource-group chainpulse-rg \
  --template-file azure-deploy.json \
  --parameters appName=chainpulse-scm geminiApiKey="YOUR_GEMINI_API_KEY"

# 4. View deployment output
az webapp show --name chainpulse-scm-app --resource-group chainpulse-rg --query defaultHostName -o tsv
```

The Web App will be live at `https://chainpulse-scm-app.azurewebsites.net`.

---

## 4. Option B: Deployment via Azure CLI

```bash
# 1. Create Resource Group
az group create --name chainpulse-rg --location centralindia

# 2. Create Free Tier App Service Plan (F1 Linux)
az appservice plan create \
  --name chainpulse-plan-free \
  --resource-group chainpulse-rg \
  --sku F1 \
  --is-linux

# 3. Create Web App configured for Python 3.12
az webapp create \
  --resource-group chainpulse-rg \
  --plan chainpulse-plan-free \
  --name chainpulse-scm-app \
  --runtime "PYTHON:3.12"

# 4. Configure Application Settings
az webapp config appsettings set \
  --resource-group chainpulse-rg \
  --name chainpulse-scm-app \
  --settings \
    SCM_DO_BUILD_DURING_DEPLOYMENT=true \
    PORT=8000 \
    GEMINI_API_KEY="YOUR_GEMINI_API_KEY" \
    CHAINPULSE_OFFLINE_AI=0

# 5. Set Startup Command
az webapp config set \
  --resource-group chainpulse-rg \
  --name chainpulse-scm-app \
  --startup-file "python connectors/pipeline.py && streamlit run app/main.py --server.port 8000 --server.address 0.0.0.0"

# 6. Deploy source code via ZIP or Git
az webapp deploy \
  --resource-group chainpulse-rg \
  --name chainpulse-scm-app \
  --src-path . \
  --type zip
```

---

## 5. Option C: Automated CI/CD via GitHub Actions

The repository includes a ready-to-run GitHub Actions workflow at `.github/workflows/azure-deploy.yml`:

1. In your GitHub repository, navigate to **Settings > Secrets and variables > Actions**.
2. Download the Publish Profile from Azure Portal: **Web App > Overview > Get publish profile**.
3. Create a repository secret named `AZURE_WEBAPP_PUBLISH_PROFILE` and paste the XML content.
4. Push code to the `main` branch. GitHub Actions will:
   - Run the full QA test suite and verify $\ge 80\%$ test coverage.
   - Automatically deploy the verified build to Azure App Service.

---

## 6. Verification & Health Monitoring

- **Live URL**: `https://chainpulse-scm-app.azurewebsites.net`
- **Streamlit Health Check Endpoint**: `https://chainpulse-scm-app.azurewebsites.net/_stcore/health`
- **Streaming Logs**:
  ```bash
  az webapp log tail --name chainpulse-scm-app --resource-group chainpulse-rg
  ```
