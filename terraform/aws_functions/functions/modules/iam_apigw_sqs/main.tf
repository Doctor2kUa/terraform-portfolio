data "aws_caller_identity" "current" {}

resource "aws_iam_role" "apigw_sqs" {
  name = "${var.release_version}-apigw-sqs"
  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{ Effect="Allow", Principal={ Service="apigateway.amazonaws.com" }, Action="sts:AssumeRole" }]
  })
}

resource "aws_iam_role_policy" "apigw_sqs_send" {
  name = "${var.release_version}-apigw-sqs-send"
  role = aws_iam_role.apigw_sqs.id
  policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{
      Effect   = "Allow",
      Action   = ["sqs:SendMessage"],
      # ← no dependency on module.sqs anymore
      Resource = "arn:aws:sqs:${var.region}:${data.aws_caller_identity.current.account_id}:*"
    }]
  })
}