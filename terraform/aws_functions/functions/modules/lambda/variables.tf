variable "sqs_queue_arn" {
  description = "ARN of the SQS queue"
  type        = string
}

variable "sqs_queue_url" {
  description = "URL of the SQS queue"
  type        = string
}

variable "lambda_runtime" {
  description = "Runtime for Lambda"
  type        = string
}

variable "handler_path" {
  description = "Handler for Lambda"
  type        = string
}

variable "code_path" {
  description = "Path to Lambda deployment ZIP"
  type        = string
}


variable "function_name" {
  description = "The path under the API root (e.g. \"messages\", \"enqueue\")."
  type        = string
  default     = "function1"
}


variable "release_version" {
  description = "The version of the release, used for naming the API Gateway."
  type        = string
  default     = "core-1-1"
}

variable "s3_bucket_name" {
  type        = string
  description = "Grant bucket-wide access to this S3 bucket."
}


variable "executor_queue_arn" { type = string } # destination
variable "executor_queue_url" { type = string }

variable "timeout" {
  description = "Lambda timeout in seconds"
  type        = number
  default     = 180
  validation {
    condition     = var.timeout >= 1 && var.timeout <= 900
    error_message = "Lambda timeout must be between 1 and 900 seconds."
  }
}

variable "memory_size" {
  description = "Lambda memory in MB"
  type        = number
  default     = 256
  validation {
    condition     = var.memory_size >= 128 && var.memory_size <= 10240
    error_message = "Lambda memory must be between 128 and 10240 MB."
  }
}

variable "lambda_layers" {
  description = "Additional Lambda layer ARNs to attach"
  type        = list(string)
  default     = []
}
