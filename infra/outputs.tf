output "app_service_name" {
  value       = azurerm_linux_web_app.main.name
  description = "Name of the deployed Azure App Service"
}

output "app_service_url" {
  value       = "https://${azurerm_linux_web_app.main.default_hostname}"
  description = "URL of the deployed application"
}

output "resource_group_name" {
  value       = azurerm_resource_group.main.name
  description = "Name of the Azure resource group"
}
