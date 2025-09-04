```hcl
# main.tf

provider "aws" {
  region = var.region
}

resource "aws_s3_bucket" "my_bucket" {
  bucket     = var.bucket_name
  acl        = "private"
  versioning {
    enabled = true
  }

  tags = {
    Name        = var.bucket_name
    Environment = "Production"
  }
}

resource "aws_s3_bucket_public_access_block" "my_bucket_access_block" {
  bucket                = aws_s3_bucket.my_bucket.id
  block_public_acls     = true
  ignore_public_acls    = true
  block_public_policy   = true
  restrict_public_buckets = true
}

output "bucket_name" {
  description = "The name of the S3 bucket"
  value       = aws_s3_bucket.my_bucket.id
}

```

```hcl
# variables.tf

variable "region" {
  description = "The AWS region to create the bucket"
  type        = string
  default     = "us-west-2"
}

variable "bucket_name" {
  description = "The name of the S3 bucket"
  type        = string
  default     = "my-unique-bucket-name"
}

```

```hcl
# outputs.tf

output "s3_bucket_arn" {
  description = "The ARN of the S3 bucket"
  value       = aws_s3_bucket.my_bucket.arn
}

output "s3_bucket_domain_name" {
  description = "The domain name of the S3 bucket"
  value       = aws_s3_bucket.my_bucket.website_domain
}

```