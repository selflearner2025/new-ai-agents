# Define input variables
variable "region" {
  description = "AWS region"
  default     = "us-east-1"
}

variable "bucket_name" {
  description = "Name for the S3 bucket"
  type        = string
}

# Choose the AWS provider
provider "aws" {
  region = var.region
}

# Create an S3 bucket
resource "aws_s3_bucket" "app_logs" {
  bucket = var.bucket_name
  acl    = "private"
  
  tags = {
    Name = "${var.bucket_name} Bucket"
    Environment = "Production"
  }

  # Enable versioning to keep a history of file versions
  versioning {
    enabled = true
  }
  
  # Enable server-side encryption by default
  server_side_encryption_configuration {
    rule {
      apply_server_side_encryption_by_default {
        sse_algorithm     = "aws:kms"
      }
    }
  }
  
  # Add a lifecycle rule to automate removal of older logs
  lifecycle_rule {
    id      = "log"
    status  = "Enabled"

    transition {
      days          = 30
      storage_class = "GLACIER"
    }
  }
}

# Output the bucket's ARN and domain name
output "bucket_arn" {
  value = aws_s3_bucket.app_logs.arn
  description = "The ARN of the bucket"
}

output "bucket_domain_name" {
  value = aws_s3_bucket.app_logs.bucket_domain_name
  description = "The domain name of the bucket"
}