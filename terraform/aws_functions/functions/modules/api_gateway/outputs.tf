output "api_id" {
  value = aws_api_gateway_rest_api.this.id
}

output "base_url" {
  value = "https://${aws_api_gateway_rest_api.this.id}.execute-api.${var.region}.amazonaws.com/${aws_api_gateway_stage.stage.stage_name}"
}

output "invoke_urls" {
  value = { for p in var.paths :
    p => "https://${aws_api_gateway_rest_api.this.id}.execute-api.${var.region}.amazonaws.com/${aws_api_gateway_stage.stage.stage_name}/${p}"
  }
}

