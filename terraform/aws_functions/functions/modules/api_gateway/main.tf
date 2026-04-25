data "aws_caller_identity" "current" {}

locals {
  # Строим ARN функции по имени пути, региону и аккаунту — без ссылок на ресурсы Lambda.
  lambda_arn_map = {
    for p in var.paths :
    p => "arn:aws:lambda:${var.region}:${data.aws_caller_identity.current.account_id}:function:${var.release_version}-${p}"
  }
}

resource "aws_api_gateway_rest_api" "this" {
  name        = var.release_version
  description = "API Gateway proxy to Lambda"
}

# /{function_name}
resource "aws_api_gateway_resource" "path" {
  for_each    = var.paths
  rest_api_id = aws_api_gateway_rest_api.this.id
  parent_id   = aws_api_gateway_rest_api.this.root_resource_id
  path_part   = each.key
}

resource "aws_api_gateway_method" "get" {
  for_each        = var.paths
  rest_api_id     = aws_api_gateway_rest_api.this.id
  resource_id     = aws_api_gateway_resource.path[each.key].id
  http_method     = "GET"
  authorization   = "NONE"
  api_key_required = false
}

resource "aws_api_gateway_method" "post" {
  for_each        = var.paths
  rest_api_id     = aws_api_gateway_rest_api.this.id
  resource_id     = aws_api_gateway_resource.path[each.key].id
  http_method     = "POST"
  authorization   = "NONE"
  api_key_required = false
}

resource "aws_api_gateway_integration" "lambda_proxy_get" {
  for_each                = var.paths
  rest_api_id             = aws_api_gateway_rest_api.this.id
  resource_id             = aws_api_gateway_resource.path[each.key].id
  http_method             = aws_api_gateway_method.get[each.key].http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"

  # Не ссылаемся на module.lambda — берём ARN из locals.
  uri = "arn:aws:apigateway:${var.region}:lambda:path/2015-03-31/functions/${local.lambda_arn_map[each.key]}/invocations"
}

resource "aws_api_gateway_integration" "lambda_proxy_post" {
  for_each                = var.paths
  rest_api_id             = aws_api_gateway_rest_api.this.id
  resource_id             = aws_api_gateway_resource.path[each.key].id
  http_method             = aws_api_gateway_method.post[each.key].http_method
  type                    = "AWS_PROXY"
  integration_http_method = "POST"

  # Не ссылаемся на module.lambda — берём ARN из locals.
  uri = "arn:aws:apigateway:${var.region}:lambda:path/2015-03-31/functions/${local.lambda_arn_map[each.key]}/invocations"
}

# Развёртывание/стадия
resource "aws_api_gateway_deployment" "deploy" {
  rest_api_id = aws_api_gateway_rest_api.this.id
  depends_on  = [
    aws_api_gateway_integration.lambda_proxy_get,
    aws_api_gateway_integration.lambda_proxy_post
  ] # деплой только после интеграций
  lifecycle { create_before_destroy = true }
  triggers  = { redeployment = timestamp() }
}

resource "aws_api_gateway_stage" "stage" {
  stage_name    = var.stage_name
  rest_api_id   = aws_api_gateway_rest_api.this.id
  deployment_id = aws_api_gateway_deployment.deploy.id

  dynamic "access_log_settings" {
    for_each = var.log_group_arn == null ? [] : [1]
    content {
      destination_arn = var.log_group_arn
      format = jsonencode({
        requestId       = "$context.requestId",
        ip              = "$context.identity.sourceIp",
        caller          = "$context.identity.caller",
        user            = "$context.identity.user",
        requestTime     = "$context.requestTime",
        httpMethod      = "$context.httpMethod",
        resourcePath    = "$context.resourcePath",
        status          = "$context.status",
        protocol        = "$context.protocol",
        responseLength  = "$context.responseLength"
      })
    }
  }
}
