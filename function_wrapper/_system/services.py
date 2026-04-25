import asyncio
import json
import re
import traceback
import uuid
from typing import Any

import aioboto3
from _system.consts import GT_SQS_QUEUE_URL
from _system.io_processor.services import process_input, process_output
from _system.logger import (
    MessageContextBuilder,
    ScopedLogger,
    aiologger_logger,
    logger_var,
)
from _system.schemas import (
    FunctionInfoSchema,
    FunctionTestCasesDataSchema,
    InputPackageSchema,
    JsonResponse,
    MetaDataSchema,
    OutputPackageSchema,
    ToExecutor,
    ToExecutorDataFromTypes,
)
from main import InputDataSchema, OutputDataSchema, main_func  # noqa

try:
    from tests import TEST_CASES
except ImportError:
    TEST_CASES: list[dict] = []

# Constant for identifying old format services
GART_CORE_STAGE = "prod"


default_response_data = {
    "headers": {"Content-Type": "application/json"},
    "isBase64Encoded": False,
}


def get_executor_file_url_fields() -> list[str]:
    """
    Extract field names from InputDataSchema that have EXECUTOR_FILE_URL in their description.

    Returns:
        List of field names that should be converted to URLs instead of base64
    """
    url_fields = []
    schema = InputDataSchema.model_json_schema()

    if "properties" in schema:
        for field_name, field_info in schema["properties"].items():
            if isinstance(field_info, dict) and "description" in field_info:
                description = field_info["description"]
                if isinstance(description, str) and "EXECUTOR_FILE_URL" in description:
                    url_fields.append(field_name)

    return url_fields


def extract_region_from_url(queue_url: str) -> str:
    match = re.search(r"https://sqs\.([a-z0-9-]+)\.amazonaws\.com", queue_url)
    if match:
        return match.group(1)
    else:
        raise ValueError("Could not extract region from SQS URL")


session = aioboto3.Session()
region = extract_region_from_url(GT_SQS_QUEUE_URL)


def extract_stage_from_event(event: dict) -> str | None:
    """
    Extract API Gateway stage from the event.

    Args:
        event: AWS Lambda event

    Returns:
        Stage name or None if not found
    """
    print(f"Event: {event}")
    # For HTTP API v2
    if "requestContext" in event:
        if "stage" in event["requestContext"]:
            return event["requestContext"]["stage"]

    # For REST API - extract from path
    if "path" in event:
        # Path format: /stage/function-name
        path_parts = event.get("path", "").strip("/").split("/")
        if path_parts:
            return path_parts[0]

    # For HTTP API v2 with rawPath
    if "rawPath" in event:
        # Path format: /stage/function-name
        path_parts = event.get("rawPath", "").strip("/").split("/")
        if path_parts:
            return path_parts[0]

    return None


def is_legacy_format(stage: str) -> bool:
    """
    Check if the function uses legacy format based on API Gateway stage.

    Args:
        stage: API Gateway stage from the URL path (e.g., 'prod')

    Returns:
        True if the function uses legacy format (stage == GART_CORE_STAGE), False otherwise
    """
    if not stage:
        return False
    return stage == GART_CORE_STAGE


def adapt_input_to_legacy(input_data: dict, stage: str) -> dict:
    """
    Adapt new format input to legacy InputPackageSchema format.

    Args:
        input_data: Input data in new format (just InputDataSchema fields)
        stage: API Gateway stage from the URL path

    Returns:
        Dictionary in InputPackageSchema format with mock metadata
    """
    if is_legacy_format(stage):
        # Already in legacy format, return as is
        return input_data

    # New format: wrap InputDataSchema fields into InputPackageSchema
    # Generate mock metadata
    mock_step_uid = str(uuid.uuid4())

    return {
        "input_data": input_data,
        "meta_data": {"step_uid": mock_step_uid, "logs": [], "error": None},
        "extra_data": {},
    }


def adapt_output_from_legacy(
    output_package: OutputPackageSchema, stage: str | None
) -> dict:
    """
    Adapt legacy OutputPackageSchema to new format if needed.

    Args:
        output_package: Output in OutputPackageSchema format
        stage: API Gateway stage from the URL path

    Returns:
        Dictionary in appropriate format based on stage
    """
    if is_legacy_format(stage):
        # Legacy format: return full OutputPackageSchema
        return (
            output_package.model_dump()
            if hasattr(output_package, "model_dump")
            else output_package
        )

    # New format: return only output_data (OutputDataSchema)
    if output_package.output_data:
        return (
            output_package.output_data.model_dump()
            if hasattr(output_package.output_data, "model_dump")
            else output_package.output_data
        )
    else:
        # If there's an error, return error information
        return {
            "error": (
                output_package.meta_data.error
                if output_package.meta_data
                else "Unknown error"
            )
        }


def handle_get_request(event) -> dict:
    func_data = FunctionInfoSchema(
        **{
            "description": (main_func.__doc__ or "").strip(),
            "input_parameters": InputDataSchema.model_json_schema(),
            "output_parameters": OutputDataSchema.model_json_schema(),
            "test_cases": [
                (
                    FunctionTestCasesDataSchema(**case)
                    if isinstance(case, dict)
                    else case
                )
                for case in TEST_CASES
            ],
        }
    )
    resp = JsonResponse(status_code=200, content=func_data)

    # Универсально достаём method и path
    if "httpMethod" in event:  # REST API
        method = event["httpMethod"]
        event["path"]
    elif "requestContext" in event and "http" in event["requestContext"]:  # HTTP API v2
        method = event["requestContext"]["http"]["method"]
        event["rawPath"]
    else:
        return {
            **default_response_data,
            "statusCode": 400,
            "body": "Unknown request format",
        }

    match method:
        case "GET":
            return {
                **default_response_data,
                "statusCode": 200,
                "body": resp.model_dump_json(),
            }
        case _:
            return {
                **default_response_data,
                "statusCode": 404,
                "body": "Not Found",
            }


async def handle_post_event_sqs(event, context):
    tasks = []
    url_fields = get_executor_file_url_fields()

    # For SQS events, we need to get stage from the message itself or use default
    # Since SQS doesn't have stage info, we'll need to check the data format
    # We'll determine based on the presence of meta_data field

    for record in event["Records"]:
        body_data = json.loads(record["body"])

        # Check if it's already in legacy format (has meta_data field)
        if all(i in body_data for i in ["meta_data", "input_data", "extra_data"]):
            # Already in legacy format
            stage = "prod"
        else:
            # New format
            stage = "new"

        # Adapt input based on detected format
        adapted_input = adapt_input_to_legacy(body_data, stage)

        input_body_processed = await process_input(adapted_input, url_fields=url_fields)
        tasks.append(process_function_result_sqs(input_body_processed, stage, context))

    await asyncio.gather(*tasks, return_exceptions=True)
    return {
        **default_response_data,
        "statusCode": 200,
        "body": json.dumps(
            {
                "message": "Processing completed successfully",
            }
        ),
    }


async def process_function_result_common(
    input_package_dict: dict[Any, Any],
    stage: str | None = None,
) -> OutputPackageSchema:
    builder_with_defaults = MessageContextBuilder(
        service_name=main_func.__name__,
        commit_hash="",
        instance_id="",
        default_trace_id="",
        default_correlation_id="",
        extra={"env": None},
    )
    logger_instance = ScopedLogger(builder_with_defaults)
    token = logger_var.set(logger_instance)
    data = None

    try:
        input_package = InputPackageSchema(**input_package_dict)
        input_data, input_metadata = (
            input_package.input_data,
            input_package.meta_data,
        )
        aiologger_logger.info(f"Function task created. Input data: {input_data}")
        result: OutputDataSchema = await (
            main_func(input_data) if input_data is not None else main_func()
        )
        data = OutputPackageSchema(
            output_data=result,
            meta_data=MetaDataSchema(
                step_uid=input_metadata.step_uid,
            ),
            extra_data=input_package.extra_data,
        )
    except Exception as e:
        aiologger_logger.error(
            f"Unexpected error while executing function. Error: {e}\n{traceback.format_exc()}"
        )
        try:
            input_package = InputPackageSchema(**input_package_dict)
            input_metadata = input_package.meta_data
            data = OutputPackageSchema(
                output_data=None,
                meta_data=MetaDataSchema(
                    step_uid=input_metadata.step_uid,
                    error="Unexpected error: " + str(e),
                ),
                extra_data=input_package.extra_data,
            )
        except Exception:
            data = OutputPackageSchema(
                output_data=None,
                meta_data=MetaDataSchema(
                    step_uid="unknown",
                    error="Unexpected error: " + str(e),
                ),
                extra_data={},
            )
    finally:
        try:
            if data is not None:
                logs = logger_instance.get_logs()
                data.meta_data.logs = logs

                output_data_processed = await process_output(
                    {
                        "output_data": (
                            data.output_data.model_dump() if data.output_data else None
                        ),
                        "meta_data": data.meta_data.model_dump(),
                    }
                )

                final_data = OutputPackageSchema(**output_data_processed)
                aiologger_logger.info(
                    f"Function task completed (core). Output data: {final_data.model_dump_json()}"
                )
                logger_var.reset(token)
                return final_data
            else:
                logger_var.reset(token)
                raise Exception("Failed to process function result - data is None")

        except Exception as e:
            aiologger_logger.error(f"Unexpected error occurred (core): {e}")
            logger_var.reset(token)
            raise Exception(e)


async def process_function_result_sqs(
    input_package: dict[Any, Any],
    stage: str | None,
    context: Any,
) -> None:
    result_data = await process_function_result_common(input_package, stage)

    to_executor = ToExecutor(
        data=result_data,
        from_=ToExecutorDataFromTypes.FUNCTION,
    )
    aiologger_logger.info(
        f"Function task completed. Output data to executor: {to_executor.model_dump_json()}"
    )

    try:
        async with session.client("sqs", region_name=region) as sqs:
            response = await sqs.send_message(
                QueueUrl=GT_SQS_QUEUE_URL,
                MessageBody=to_executor.model_dump_json(),
            )
        aiologger_logger.info(f"Message sent to SQS: {response['MessageId']}")
        return response["MessageId"]
    except Exception as e:
        aiologger_logger.error(f"Unexpected error occurred in SQS sending: {e}")
        raise Exception(e)


async def process_function_result_http(event: dict[Any, Any]) -> dict:
    try:
        # Extract stage from event
        stage = extract_stage_from_event(event)

        # Get body
        body = event.get("body")
        if body is None:
            return {
                **default_response_data,
                "statusCode": 400,
                "body": json.dumps({"error": "Request body is required"}),
            }

        # Parse body
        if isinstance(body, str):
            try:
                body_data = json.loads(body)
            except json.JSONDecodeError:
                return {
                    **default_response_data,
                    "statusCode": 400,
                    "body": json.dumps({"error": "Invalid JSON in request body"}),
                }
        else:
            body_data = body

        # Adapt input based on stage
        adapted_input = adapt_input_to_legacy(body_data, stage)

        url_fields = get_executor_file_url_fields()
        input_body_processed = await process_input(adapted_input, url_fields=url_fields)
        result = await process_function_result_common(input_body_processed, stage)

        # Adapt output based on stage
        output_data = adapt_output_from_legacy(result, stage)

        return {
            **default_response_data,
            "statusCode": 200,
            "body": json.dumps(output_data),
        }

    except Exception as e:
        aiologger_logger.error(
            f"Error in process_function_result_http: {e}\n{traceback.format_exc()}"
        )
        return {
            **default_response_data,
            "statusCode": 500,
            "body": json.dumps({"error": f"Internal server error: {str(e)}"}),
        }
