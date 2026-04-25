
resource "aws_s3_bucket" "function_bucket" {
  bucket = "${var.release_version}-bucket"
  force_destroy = var.force_destroy
}



resource "aws_s3_bucket_public_access_block" "function_bucket" {
  bucket                  = aws_s3_bucket.function_bucket.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_versioning" "function_bucket" {
  bucket = aws_s3_bucket.function_bucket.id
  versioning_configuration {
    status = var.versioning ? "Enabled" : "Suspended"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "function_bucket" {
  bucket = aws_s3_bucket.function_bucket.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}
