output "queue_url" {
  description = "The URL of the SQS queue"
  value       = aws_sqs_queue.queue.id
}

output "queue_arn" {
  description = "The ARN of the SQS queue"
  value       = aws_sqs_queue.queue.arn
}

output "queue_name" {
  description = "The name of the SQS queue"
  value       = aws_sqs_queue.queue.name
}

output "executor_queue_arn" {
  value       = var.create_executor ? aws_sqs_queue.executor_queue[0].arn : null
  description = "ARN of shared executor queue"
}

output "executor_queue_url" {
  value       = var.create_executor ? aws_sqs_queue.executor_queue[0].id : null
  description = "URL of shared executor queue"
}