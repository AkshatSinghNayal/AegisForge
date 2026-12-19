# Render replaces AWS ALB/RDS/ElastiCache/API compute in the selected hybrid scope.
# AWS compute is opt-in and dedicated exclusively to the scanner daemon.
resource "aws_vpc" "scanner" {
  count                = var.enable_scanner_vm ? 1 : 0
  cidr_block           = "10.77.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true
}
data "aws_availability_zones" "available" { state = "available" }
resource "aws_subnet" "public" {
  count             = var.enable_scanner_vm ? 1 : 0
  vpc_id            = aws_vpc.scanner[0].id
  cidr_block        = "10.77.1.0/24"
  availability_zone = data.aws_availability_zones.available.names[0]
}
resource "aws_subnet" "private" {
  count             = var.enable_scanner_vm ? 1 : 0
  vpc_id            = aws_vpc.scanner[0].id
  cidr_block        = "10.77.2.0/24"
  availability_zone = data.aws_availability_zones.available.names[0]
}
resource "aws_internet_gateway" "scanner" {
  count  = var.enable_scanner_vm ? 1 : 0
  vpc_id = aws_vpc.scanner[0].id
}
resource "aws_route_table" "public" {
  count  = var.enable_scanner_vm ? 1 : 0
  vpc_id = aws_vpc.scanner[0].id
  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.scanner[0].id
  }
}
resource "aws_route_table_association" "public" {
  count          = var.enable_scanner_vm ? 1 : 0
  subnet_id      = aws_subnet.public[0].id
  route_table_id = aws_route_table.public[0].id
}
resource "aws_security_group" "scanner" {
  count       = var.enable_scanner_vm ? 1 : 0
  name_prefix = "${var.name}-scanner-"
  vpc_id      = aws_vpc.scanner[0].id
  description = "No ingress; SSM management. HTTPS AWS APIs and authorized HTTP(S) targets."
  egress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "AWS APIs and authorized HTTPS targets; per-job gateway restricts scope"
  }
  egress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Authorized HTTP targets; per-job gateway restricts scope"
  }
  egress {
    from_port   = 6379
    to_port     = 6379
    protocol    = "tcp"
    cidr_blocks = [var.redis_egress_cidr]
    description = "One operator-reviewed Render TLS broker destination"
  }
}
resource "aws_iam_role" "scanner" {
  count       = var.enable_scanner_vm ? 1 : 0
  name_prefix = "${var.name}-scanner-"
  assume_role_policy = jsonencode({ Version = "2012-10-17", Statement = [
    { Effect = "Allow", Principal = { Service = "ec2.amazonaws.com" }, Action = "sts:AssumeRole" }
  ] })
}
resource "aws_iam_role_policy_attachment" "ssm" {
  count      = var.enable_scanner_vm ? 1 : 0
  role       = aws_iam_role.scanner[0].name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}
resource "aws_iam_role_policy" "scanner" {
  count = var.enable_scanner_vm ? 1 : 0
  role  = aws_iam_role.scanner[0].name
  policy = jsonencode({ Version = "2012-10-17", Statement = [
    { Effect = "Allow", Action = ["secretsmanager:GetSecretValue"], Resource = aws_secretsmanager_secret.scanner.arn },
    { Effect = "Allow", Action = ["s3:PutObject", "s3:PutObjectTagging"], Resource = "${aws_s3_bucket.storage["artifacts"].arn}/*" },
    { Effect = "Allow", Action = ["kms:GenerateDataKey"], Resource = aws_kms_key.storage["artifacts"].arn, Condition = { StringEquals = { "kms:ViaService" = "s3.${var.region}.amazonaws.com" } } },
    { Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = "${aws_cloudwatch_log_group.scanner.arn}:*" }
  ] })
}
resource "aws_iam_instance_profile" "scanner" {
  count       = var.enable_scanner_vm ? 1 : 0
  name_prefix = "${var.name}-scanner-"
  role        = aws_iam_role.scanner[0].name
}
resource "aws_instance" "scanner" {
  count                  = var.enable_scanner_vm ? 1 : 0
  ami                    = var.scanner_ami_id
  instance_type          = var.scanner_instance_type
  subnet_id              = aws_subnet.public[0].id
  vpc_security_group_ids = [aws_security_group.scanner[0].id]
  iam_instance_profile   = aws_iam_instance_profile.scanner[0].name
  monitoring             = true
  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 2
  }
  root_block_device {
    encrypted   = true
    volume_type = "gp3"
    volume_size = 40
  }
  lifecycle {
    precondition {
      condition     = can(regex("^ami-[0-9a-f]+$", var.scanner_ami_id)) && var.redis_egress_cidr != ""
      error_message = "A reviewed AMI and exact TLS broker destination /32 are required."
    }
  }
  tags = { Name = "${var.name}-scanner" }
}
resource "aws_eip" "scanner" {
  count      = var.enable_scanner_vm ? 1 : 0
  domain     = "vpc"
  instance   = aws_instance.scanner[0].id
  depends_on = [aws_internet_gateway.scanner]
}
