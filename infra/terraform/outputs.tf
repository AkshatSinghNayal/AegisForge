output "buckets" { value = { for k, v in aws_s3_bucket.storage : k => v.id } }
output "kms_key_arns" { value = { for k, v in aws_kms_key.storage : k => v.arn } }
output "reports_policy_arn" { value = aws_iam_policy.reports.arn }
output "retention_policy_arn" { value = aws_iam_policy.retention.arn }
output "scanner_secret_arn" { value = aws_secretsmanager_secret.scanner.arn }
output "scanner_public_ip" { value = one(aws_eip.scanner[*].public_ip) }
output "scanner_instance_id" { value = one(aws_instance.scanner[*].id) }
