import asyncio
from _system.services import (
    default_response_data,
    handle_get_request,
    handle_post_event_sqs,
    process_function_result_http,
)


def _handle_http_request(method: str, event: dict):
    if method == "GET":
        return handle_get_request(event)
    elif method == "POST":
        # Prevent "event loop is closed" error!
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        return loop.run_until_complete(process_function_result_http(event))


def lambda_handler(event, context):

    # 1. Check: API Gateway (HTTP API v2)
    if "requestContext" in event and "http" in event["requestContext"]:
        method = event["requestContext"]["http"]["method"]
        return _handle_http_request(method, event)

    # 2. Check: API Gateway (REST API)
    elif "httpMethod" in event:
        method = event["httpMethod"]
        return _handle_http_request(method, event)

    # 3. Check: SQS
    elif "Records" in event and event["Records"][0].get("eventSource") == "aws:sqs":
        # Prevent "event loop is closed" error!
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        return loop.run_until_complete(handle_post_event_sqs(event, context))

    # 4. Other types of events (Kinesis, SNS, EventBridge, etc.)
    else:
        return {
            **default_response_data,
            "statusCode": 400,
            "body": "Unknown event source",
        }
