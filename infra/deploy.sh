#!/bin/bash
set -euo pipefail

# --- Configuration ---
RESOURCE_GROUP="rg-ai-agent"
LOCATION="eastus"
APP_SERVICE_PLAN="plan-ai-agent"
WEB_APP_NAME="azure-ai-agent-$(openssl rand -hex 4)"
SKU="B1"

echo "=== Azure AI Agent — Infrastructure Provisioning ==="
echo "Resource Group:    $RESOURCE_GROUP"
echo "Location:          $LOCATION"
echo "App Service Plan:  $APP_SERVICE_PLAN"
echo "Web App:           $WEB_APP_NAME"
echo ""

# 1. Resource Group
echo "Creating resource group..."
az group create --name "$RESOURCE_GROUP" --location "$LOCATION" --output none

# 2. App Service Plan (Linux)
echo "Creating App Service Plan ($SKU)..."
az appservice plan create \
  --name "$APP_SERVICE_PLAN" \
  --resource-group "$RESOURCE_GROUP" \
  --sku "$SKU" \
  --is-linux \
  --output none

# 3. Web App (Docker container)
echo "Creating Web App..."
az webapp create \
  --name "$WEB_APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --plan "$APP_SERVICE_PLAN" \
  --runtime "PYTHON:3.12" \
  --output none

# 4. Configure startup command
az webapp config set \
  --name "$WEB_APP_NAME" \
  --resource-group "$RESOURCE_GROUP" \
  --startup-file "uvicorn src.main:app --host 0.0.0.0 --port 8000" \
  --output none

echo ""
echo "=== Done ==="
echo "Web App URL: https://${WEB_APP_NAME}.azurewebsites.net"
echo ""
echo "Next steps:"
echo "  1. Set environment variables:"
echo "     az webapp config appsettings set --name $WEB_APP_NAME --resource-group $RESOURCE_GROUP \\"
echo "       --settings AZURE_OPENAI_ENDPOINT=... AZURE_OPENAI_API_KEY=... AZURE_OPENAI_DEPLOYMENT=gpt-4o API_KEY=..."
echo "  2. Deploy your code:"
echo "     az webapp up --name $WEB_APP_NAME --resource-group $RESOURCE_GROUP --runtime 'PYTHON:3.12'"
