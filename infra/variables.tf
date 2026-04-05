variable "resource_group_name" {
  type        = string
  description = "Azure resource group name"
  default     = "rg-proddemo-prod"
}

variable "location" {
  type        = string
  description = "Azure region"
  default     = "canadacentral"
}

variable "workload" {
  type        = string
  description = "Workload name used in resource naming"
  default     = "proddemo"
}

variable "environment" {
  type        = string
  description = "Environment name (prod, staging, dev)"
  default     = "prod"
}

variable "alert_email" {
  type        = string
  description = "Email address for on-call alerts"
  default     = "oncall@yourcompany.com"
}
