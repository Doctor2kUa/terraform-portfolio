variable "sqs_queue_name" {
  description = "name of the SQS queue"
  type        = string
  default     = "queue1"
}

variable "function_name" {
  description = "The path under the API root (e.g. \"messages\", \"enqueue\")."
  type        = string
  default = "function1"
}


variable "release_version" {
  description = "The version of the release, used for naming the API Gateway."
  type        = string
  default     = "core-1-1"
}

variable "create_executor" {
  type    = bool
  default = false
}