variable "region" {
  type    = string
  default = "ap-southeast-1"
}
variable "name" {
  type    = string
  default = "aegisforge"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,24}$", var.name))
    error_message = "Use a short lowercase resource prefix."
  }
}
variable "enable_scanner_vm" {
  type    = bool
  default = false
}
variable "scanner_ami_id" {
  description = "Reviewed stable Linux AMI with rootless Docker, cgroup v2 CPU delegation, SSM and CloudWatch agents. No boot-time curl installers."
  type        = string
  default     = ""
}
variable "scanner_instance_type" {
  type    = string
  default = "t3.large"
}
variable "redis_egress_cidr" {
  description = "Exact external Render Redis destination IPv4 /32, reviewed for DNS changes before enabling the scanner."
  type        = string
  default     = ""
  validation {
    condition     = var.redis_egress_cidr == "" || (can(cidrhost(var.redis_egress_cidr, 0)) && endswith(var.redis_egress_cidr, "/32"))
    error_message = "Use an exact Redis destination /32."
  }
}
variable "alarm_topic_arn" {
  description = "Existing operator-controlled SNS alarm destination; empty means alarms have no notification action."
  type        = string
  default     = ""
}
