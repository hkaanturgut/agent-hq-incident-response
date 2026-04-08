terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }

  backend "azurerm" {}
}

provider "azurerm" {
  features {}
}

resource "azurerm_resource_group" "main" {
  name     = var.resource_group_name
  location = var.location
}

resource "azurerm_service_plan" "main" {
  name                = "asp-${var.workload}-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  os_type             = "Linux"
  sku_name            = "B1"
}

resource "azurerm_linux_web_app" "main" {
  name                = "app-${var.workload}-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  service_plan_id     = azurerm_service_plan.main.id

  site_config {
    application_stack {
      python_version = "3.12"
    }
    app_command_line = "gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app"
  }

  app_settings = {
    "AZURE_RESOURCE_GROUP"            = var.resource_group_name
    "AZURE_APP_SERVICE_NAME"          = "app-${var.workload}-${var.environment}"
    "SCM_DO_BUILD_DURING_DEPLOYMENT"  = "false"
    "PYTHONPATH"                      = "/home/site/wwwroot/.python_packages/lib/site-packages:/home/site/wwwroot"
  }
}
