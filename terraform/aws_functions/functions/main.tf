
# fetch account ID for integration URI
data "aws_caller_identity" "current" {}
data "aws_region" "current" {}

locals {
  paths = toset(keys(var.function_list))
  lambda_function_arns = {
    for name in keys(var.function_list) : name => module.lambda[name].lambda_function_arn
  }
  function_layers = {
    for name, cfg in var.function_list : name => (
      cfg.lambda_layer_zip_path == null ? "" : trimspace(cfg.lambda_layer_zip_path)
    )
  }
  otel_layer_arn = trimspace(var.otel_layer_arn)

}


# Create one SQS per function
module "sqs" {
  source   = "./modules/sqs"
  for_each = var.function_list

  release_version = var.release_version
  function_name   = each.key
  # sqs_queue_name is not needed if your module names by release_version+function_name
}

module "iam_apigw_sqs" {
  source          = "./modules/iam_apigw_sqs"
  release_version = var.release_version
  region          = var.region
}

module "logging" {
  source          = "./modules/logging"
  release_version = var.release_version
}

module "api_gateway" {
  source          = "./modules/api_gateway"
  release_version = var.release_version
  region          = var.region
  log_group_arn   = module.logging.log_group_arn
  paths           = local.paths
  stage_name      = "prod"
  lambda_arn_map  = local.lambda_function_arns
}

resource "aws_lambda_layer_version" "function_deps" {
  for_each = {
    for name, layer_path in local.function_layers : name => {
      path    = layer_path
      runtime = var.function_list[name].lambda_runtime
    }
    if layer_path != ""
  }

  layer_name          = "${var.release_version}-${each.key}-deps"
  description         = "Dependencies for ${var.release_version}-${each.key}"
  compatible_runtimes = [each.value.runtime]
  filename            = each.value.path
  source_code_hash    = filebase64sha256(each.value.path)
}

# Create one Lambda per function wired to its SQS
module "lambda" {
  source          = "./modules/lambda"
  for_each        = var.function_list
  function_name   = each.key
  release_version = var.release_version

  # source (trigger) queue for this lambda
  sqs_queue_arn = module.sqs[each.key].queue_arn
  sqs_queue_url = module.sqs[each.key].queue_url

  # Destination (executor queue)
  executor_queue_arn = module.executor_sqs.executor_queue_arn
  executor_queue_url = module.executor_sqs.executor_queue_url

  lambda_runtime = each.value.lambda_runtime
  handler_path   = each.value.lambda_handler
  code_path      = each.value.lambda_zip_path
  s3_bucket_name = module.s3.bucket_name
  lambda_layers = compact(concat(
    [local.otel_layer_arn],
    local.function_layers[each.key] != ""
    ? [aws_lambda_layer_version.function_deps[each.key].arn]
    : []
  ))
}

module "s3" {
  source          = "./modules/s3"
  release_version = var.release_version
  # versioning   = true
  # force_destroy = false
}

module "executor_sqs" {
  source          = "./modules/sqs"
  release_version = var.release_version
  function_name   = "executor"
  create_executor = true
}

# Move failed messages from each function's main queue -> shared executor DLQ
resource "aws_sqs_queue_redrive_policy" "to_executor" {
  for_each  = var.function_list
  queue_url = module.sqs[each.key].queue_url
  redrive_policy = jsonencode({
    deadLetterTargetArn = module.executor_sqs.executor_queue_arn
    maxReceiveCount     = 1
  })
}
