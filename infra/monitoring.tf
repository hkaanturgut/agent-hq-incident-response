resource "azurerm_monitor_metric_alert" "cpu_alert" {
  name                = "alert-cpu-${var.workload}-${var.environment}"
  resource_group_name = azurerm_resource_group.main.name
  scopes              = [azurerm_service_plan.main.id]
  description         = "Alert when CPU exceeds threshold"
  severity            = 2
  frequency           = "PT1M"
  window_size         = "PT5M"

  criteria {
    metric_namespace = "Microsoft.Web/serverfarms"
    metric_name      = "CpuPercentage"
    aggregation      = "Average"
    operator         = "GreaterThan"
    threshold        = 80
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
