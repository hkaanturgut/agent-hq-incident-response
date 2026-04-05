import os

AZURE_SUBSCRIPTION_ID = os.getenv("AZURE_SUBSCRIPTION_ID", "")
AZURE_RESOURCE_GROUP = os.getenv("AZURE_RESOURCE_GROUP", "rg-proddemo-prod")
AZURE_APP_SERVICE_NAME = os.getenv("AZURE_APP_SERVICE_NAME", "app-proddemo-prod")
ALERT_EMAIL = os.getenv("ALERT_EMAIL", "oncall@yourcompany.com")
