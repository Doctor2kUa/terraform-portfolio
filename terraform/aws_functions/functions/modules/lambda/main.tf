resource "aws_iam_role" "lambda_exec_role" {
  name = "${var.release_version}-lambda-${var.function_name}-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
}



resource "aws_lambda_function" "process_sqs_message" {
  function_name    = "${var.release_version}-${var.function_name}"
  role             = aws_iam_role.lambda_exec_role.arn
  handler          = var.handler_path
  runtime          = var.lambda_runtime
  filename         = var.code_path
  source_code_hash = filebase64sha256(var.code_path)
  layers           = var.lambda_layers
  depends_on = [
    aws_cloudwatch_log_group.lambda
  ]

  timeout     = var.timeout
  memory_size = var.memory_size
  environment {
    variables = {
      GT_SQS_QUEUE_URL  = var.executor_queue_url
      GT_S3_BUCKET_NAME = var.s3_bucket_name
    }
  }
}

resource "aws_lambda_event_source_mapping" "sqs_trigger" {
  event_source_arn = var.sqs_queue_arn
  function_name    = aws_lambda_function.process_sqs_message.arn
  batch_size       = 1
  enabled          = true

  depends_on = [aws_lambda_function.process_sqs_message]
  #  lifecycle {
  #    create_before_destroy = true
  #  }
}

data "aws_caller_identity" "current" {}

resource "aws_lambda_permission" "allow_apigw" {
  statement_id  = "AllowAPIGatewayInvoke-${var.release_version}-${var.function_name}"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.process_sqs_message.function_name
  principal     = "apigateway.amazonaws.com"

  # Без привязки к конкретному API — разрешаем вызов из любого API Gateway В ЭТОМ аккаунте.
  source_account = data.aws_caller_identity.current.account_id
}



resource "aws_lambda_function_event_invoke_config" "destinations" {
  function_name = aws_lambda_function.process_sqs_message.function_name

  destination_config {
    on_success { destination = var.executor_queue_arn }
  }

  maximum_event_age_in_seconds = 3600
  maximum_retry_attempts       = 0

  depends_on = [aws_lambda_function.process_sqs_message]
}

resource "aws_iam_role_policy" "lambda_sqs_policy" {
  name = "${var.release_version}-lambda-sqs-${var.function_name}-policy"
  role = aws_iam_role.lambda_exec_role.id



  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "sqs:ReceiveMessage",
          "sqs:DeleteMessage",
          "sqs:GetQueueAttributes",
          "sqs:SendMessage"
        ]
        Resource = var.sqs_queue_arn
      },
      {
        Effect = "Allow"
        Action = [
          "sqs:SendMessage"
        ]
        Resource = var.executor_queue_arn
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:*"
      }
    ]
  })
}

resource "aws_iam_role_policy" "s3_bucket_access" {
  name = "${var.release_version}-${var.function_name}-s3"
  role = aws_iam_role.lambda_exec_role.id

  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [
      {
        Effect   = "Allow",
        Action   = ["s3:ListBucket", "s3:GetBucketLocation"],
        Resource = "arn:aws:s3:::${var.s3_bucket_name}"
      },
      {
        Effect = "Allow",
        Action = [
          "s3:GetObject", "s3:PutObject", "s3:DeleteObject",
          "s3:AbortMultipartUpload", "s3:ListMultipartUploadParts"
        ],
        Resource = "arn:aws:s3:::${var.s3_bucket_name}/*"
      }
    ]
  })
}

resource "aws_cloudwatch_log_group" "lambda" {
  name              = "/aws/lambda/${var.release_version}-${var.function_name}"
  retention_in_days = 1

}
