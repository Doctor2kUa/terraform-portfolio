output "log_group_arn" {
  value       = aws_cloudwatch_log_group.apigw_logs.arn
  description = "ARN of the CloudWatch log group for API Gateway"
}