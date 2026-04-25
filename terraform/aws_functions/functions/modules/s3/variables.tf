variable "release_version" {
  description = "Bucket name. Must be globally unique."
  type        = string
}

variable "versioning" {
  type        = bool
  default     = false
  description = "Enable S3 versioning."
}

variable "force_destroy" {
  type        = bool
  default     = false
  description = "Allow destroy even if bucket not empty."
}
