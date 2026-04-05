# BUG: threshold = 5 causes constant false-positive alerts in production
# Correct value should be 80 (matching CPU_THRESHOLD in app/alerts.py)
# BUG: this resource has drifted from what is deployed in Azure
resource "azurerm_monitor_metric_alert" "cpu_alert" {
  name                = "alert-cpu-${var.workload}-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  scopes              = [azurerm_linux_web_app.main.id]
  description         = "Alert when CPU exceeds threshold"
  severity            = 2
  frequency           = "PT1M"
  window_size         = "PT5M"

  criteria {
    metric_namespace = "Microsoft.Web/sites"
    metric_name      = "CpuPercentage"
    aggregation      = "Average"
    operator         = "GreaterThan"
    threshold        = 5 # BUG: should be 80 to match app/alerts.py CPU_THRESHOLD
  }

  action {
    action_group_id = azurerm_monitor_action_group.oncall.id
  }
}

resource "azurerm_monitor_action_group" "oncall" {
  name                = "ag-oncall-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  short_name          = "oncall"

  email_receiver {
    name                    = "On-Call Engineer"
    email_address           = var.alert_email
    use_common_alert_schema = true
  }
}
