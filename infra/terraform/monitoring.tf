resource "aws_cloudwatch_log_group" "scanner" {
  name              = "/${var.name}/scanner"
  retention_in_days = 14
  lifecycle { prevent_destroy = true }
}
resource "aws_cloudwatch_metric_alarm" "scanner_status" {
  count               = var.enable_scanner_vm ? 1 : 0
  alarm_name          = "${var.name}-scanner-status"
  namespace           = "AWS/EC2"
  metric_name         = "StatusCheckFailed"
  statistic           = "Maximum"
  period              = 60
  evaluation_periods  = 2
  comparison_operator = "GreaterThanThreshold"
  threshold           = 0
  treat_missing_data  = "breaching"
  dimensions          = { InstanceId = aws_instance.scanner[0].id }
  alarm_actions       = var.alarm_topic_arn == "" ? [] : [var.alarm_topic_arn]
}
resource "aws_cloudwatch_metric_alarm" "scanner_cpu" {
  count               = var.enable_scanner_vm ? 1 : 0
  alarm_name          = "${var.name}-scanner-cpu"
  namespace           = "AWS/EC2"
  metric_name         = "CPUUtilization"
  statistic           = "Average"
  period              = 300
  evaluation_periods  = 3
  comparison_operator = "GreaterThanThreshold"
  threshold           = 85
  dimensions          = { InstanceId = aws_instance.scanner[0].id }
  alarm_actions       = var.alarm_topic_arn == "" ? [] : [var.alarm_topic_arn]
}
resource "aws_cloudwatch_dashboard" "scanner" {
  count          = var.enable_scanner_vm ? 1 : 0
  dashboard_name = "${var.name}-scanner"
  dashboard_body = jsonencode({ widgets = [{
    type = "metric", x = 0, y = 0, width = 12, height = 6,
    properties = { title = "Scanner VM", region = var.region, view = "timeSeries", metrics = [
      ["AWS/EC2", "CPUUtilization", "InstanceId", aws_instance.scanner[0].id],
      ["AWS/EC2", "StatusCheckFailed", "InstanceId", aws_instance.scanner[0].id]
    ] }
  }] })
}
