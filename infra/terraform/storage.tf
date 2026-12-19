data "aws_caller_identity" "current" {}
locals {
  stores = toset(["reports", "artifacts"])
}
resource "aws_kms_key" "storage" {
  for_each                = local.stores
  description             = "AegisForge ${each.key}; separate access boundaries"
  enable_key_rotation     = true
  deletion_window_in_days = 30
  lifecycle { prevent_destroy = true }
}
resource "aws_kms_alias" "storage" {
  for_each      = local.stores
  name          = "alias/${var.name}-${each.key}"
  target_key_id = aws_kms_key.storage[each.key].key_id
}
resource "aws_s3_bucket" "storage" {
  for_each      = local.stores
  bucket_prefix = "${var.name}-${each.key}-"
  force_destroy = false
  lifecycle { prevent_destroy = true }
}
resource "aws_s3_bucket_ownership_controls" "storage" {
  for_each = local.stores
  bucket   = aws_s3_bucket.storage[each.key].id
  rule { object_ownership = "BucketOwnerEnforced" }
}
resource "aws_s3_bucket_public_access_block" "storage" {
  for_each                = local.stores
  bucket                  = aws_s3_bucket.storage[each.key].id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}
resource "aws_s3_bucket_versioning" "storage" {
  for_each = local.stores
  bucket   = aws_s3_bucket.storage[each.key].id
  versioning_configuration { status = "Enabled" }
}
resource "aws_s3_bucket_server_side_encryption_configuration" "storage" {
  for_each = local.stores
  bucket   = aws_s3_bucket.storage[each.key].id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.storage[each.key].arn
    }
  }
}
data "aws_iam_policy_document" "bucket" {
  for_each = local.stores
  statement {
    sid       = "DenyInsecureTransport"
    effect    = "Deny"
    actions   = ["s3:*"]
    resources = [aws_s3_bucket.storage[each.key].arn, "${aws_s3_bucket.storage[each.key].arn}/*"]
    principals {
      type        = "*"
      identifiers = ["*"]
    }
    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }
  statement {
    sid       = "RequireKMSHeader"
    effect    = "Deny"
    actions   = ["s3:PutObject"]
    resources = ["${aws_s3_bucket.storage[each.key].arn}/*"]
    principals {
      type        = "*"
      identifiers = ["*"]
    }
    condition {
      test     = "StringNotEquals"
      variable = "s3:x-amz-server-side-encryption"
      values   = ["aws:kms"]
    }
  }
  statement {
    sid       = "RequireCorrectKey"
    effect    = "Deny"
    actions   = ["s3:PutObject"]
    resources = ["${aws_s3_bucket.storage[each.key].arn}/*"]
    principals {
      type        = "*"
      identifiers = ["*"]
    }
    condition {
      test     = "StringNotEquals"
      variable = "s3:x-amz-server-side-encryption-aws-kms-key-id"
      values   = [aws_kms_key.storage[each.key].arn]
    }
  }
}
resource "aws_s3_bucket_policy" "storage" {
  for_each = local.stores
  bucket   = aws_s3_bucket.storage[each.key].id
  policy   = data.aws_iam_policy_document.bucket[each.key].json
}
resource "aws_s3_bucket_lifecycle_configuration" "storage" {
  for_each   = local.stores
  bucket     = aws_s3_bucket.storage[each.key].id
  depends_on = [aws_s3_bucket_versioning.storage]
  rule {
    id     = "abort-incomplete-uploads"
    status = "Enabled"
    filter {}
    abort_incomplete_multipart_upload { days_after_initiation = 1 }
  }
  rule {
    id     = "bound-version-history"
    status = "Enabled"
    filter {}
    noncurrent_version_expiration { noncurrent_days = 7 }
    expiration { expired_object_delete_marker = true }
  }
  dynamic "rule" {
    for_each = each.key == "artifacts" ? { restricted = 7, redacted = 30 } : { reports = 30 }
    content {
      id     = "expire-${rule.key}"
      status = "Enabled"
      filter {
        dynamic "tag" {
          for_each = each.key == "artifacts" ? [rule.key] : []
          content {
            key   = "classification"
            value = tag.value
          }
        }
      }
      expiration { days = rule.value }
    }
  }
}
resource "aws_iam_policy" "reports" {
  name_prefix = "${var.name}-reports-"
  description = "Attach only to a dedicated Render API service identity; Terraform creates no access keys."
  policy = jsonencode({ Version = "2012-10-17", Statement = [
    { Effect = "Allow", Action = ["s3:PutObject", "s3:GetObject", "s3:DeleteObject"], Resource = "${aws_s3_bucket.storage["reports"].arn}/*" },
    { Effect = "Allow", Action = ["kms:GenerateDataKey", "kms:Decrypt"], Resource = aws_kms_key.storage["reports"].arn, Condition = { StringEquals = { "kms:ViaService" = "s3.${var.region}.amazonaws.com" } } }
  ] })
}
resource "aws_iam_policy" "retention" {
  name_prefix = "${var.name}-retention-"
  description = "Separate maintenance identity only; never attach to ordinary API/scanner identities."
  policy = jsonencode({ Version = "2012-10-17", Statement = [
    { Effect = "Allow", Action = ["s3:ListBucketVersions"], Resource = aws_s3_bucket.storage["artifacts"].arn },
    { Effect = "Allow", Action = ["s3:DeleteObjectVersion"], Resource = "${aws_s3_bucket.storage["artifacts"].arn}/*" }
  ] })
}
resource "aws_secretsmanager_secret" "scanner" {
  name_prefix             = "${var.name}/scanner-"
  description             = "Broker and three Fernet keys; populate out of band, never in Terraform state."
  recovery_window_in_days = 30
  lifecycle { prevent_destroy = true }
}
