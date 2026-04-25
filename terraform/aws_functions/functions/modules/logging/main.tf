resource "aws_cloudwatch_log_group" "apigw_logs" {
  name              = "/aws/apigateway/${var.release_version}/access"
  retention_in_days = 1
}