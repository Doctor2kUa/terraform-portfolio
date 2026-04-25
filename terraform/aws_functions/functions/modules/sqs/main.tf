resource "aws_sqs_queue" "queue" {
  name = "${var.release_version}-${var.function_name}"
}

resource "aws_sqs_queue" "executor_queue" {
  name = "${var.release_version}-executor"
  count = var.create_executor ? 1 : 0
}
