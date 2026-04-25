import os


GT_SQS_QUEUE_URL = os.getenv("GT_SQS_QUEUE_URL")
GT_S3_BUCKET_NAME = os.getenv("GT_S3_BUCKET_NAME")
if not all([GT_SQS_QUEUE_URL, GT_S3_BUCKET_NAME]):
    raise ValueError(
        "GT_SQS_QUEUE_URL and GT_S3_BUCKET_NAME environment variables must be set"
    )
