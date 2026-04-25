output "lambda_function_arn" {
  value       = aws_lambda_function.process_sqs_message.arn
  description = "ARN of the Lambda Function"
}