import asyncio
import json
import os
import re
import traceback
from typing import Any

from _system.consts import GT_SQS_QUEUE_URL
import aioboto3
from _system.logger import ScopedLogger, MessageContextBuilder
from _system.logger import aiologger_logger, logger_var
from _system.schemas import (
    FunctionInfoSchema,
    FunctionTestCasesDataSchema,
    JsonResponse,
    ToExecutor,
    ToExecutorDataFromTypes
)
from _system.schemas import (
    MetaDataSchema,
    OutputPackageSchema,
    InputPackageSchema,
)
from _system.io_processor.services import process_input, process_output
from main import main_func, InputDataSchema, OutputDataSchema  # noqa

try:
    from tests import TEST_CASES
except ImportError:
    TEST_CASES: list[dict] = []

default_response_data = {
    "headers": {"Content-Type": "application/json"},
    "isBase64Encoded": False,
}


def extract_region_from_url(queue_url: str) -> str:
    match = re.search(r"https://sqs\.([a-z0-9-]+)\.amazonaws\.com", queue_url)
    if match:
        return match.group(1)
    else:
        raise ValueError("Could not extract region from SQS URL")


session = aioboto3.Session()
region = extract_region_from_url(GT_SQS_QUEUE_URL)


def handle_get_request(event) -> dict:
    func_data = FunctionInfoSchema(
        **{
            "description": (main_func.__doc__ or "").strip(),
            "input_parameters": InputDataSchema.model_json_schema(),
            "output_parameters": OutputDataSchema.model_json_schema(),
            "test_cases": [
                (FunctionTestCasesDataSchema(**case) if isinstance(case, dict) else case) 
                for case in TEST_CASES
            ],
        }
    )
    resp = JsonResponse(
        status_code=200,
        content=func_data
    )

    # Универсально достаём method и path
    if "httpMethod" in event:  # REST API
        method = event["httpMethod"]
        path = event["path"]
    elif "requestContext" in event and "http" in event["requestContext"]:  # HTTP API v2
        method = event["requestContext"]["http"]["method"]
        path = event["rawPath"]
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

    for record in event["Records"]:
        input_body_processed = await process_input(json.loads(record["body"]))
        # input_body_processed = json.loads(record["body"])
        message = InputPackageSchema(**input_body_processed)
        tasks.append(process_function_result(message, context))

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


async def process_function_result(
    input_package: InputPackageSchema,
    context: Any,
) -> None:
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

    input_data, input_metadata = (
        input_package.input_data,
        input_package.meta_data,
    )
    aiologger_logger.info(f"Function task created. Input data: {input_data}")
    try:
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
        data = OutputPackageSchema(
            output_data=None,
            meta_data=MetaDataSchema(
                step_uid=input_metadata.step_uid,
                error="Unexpected error: " + str(e),
            ),
            extra_data=input_package.extra_data,
        )
    finally:
        try:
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
            # output_data_processed = {
            #         "output_data": (
            #             data.output_data.model_dump() if data.output_data else None
            #         ),
            #         "meta_data": data.meta_data.model_dump(),
            #     }
            to_executor = ToExecutor(
                data=OutputPackageSchema(**output_data_processed),
                from_=ToExecutorDataFromTypes.FUNCTION,
            )
            aiologger_logger.info(
                f"Function task completed. Output data to executor: {to_executor.model_dump_json()}"
            )
            async with session.client("sqs", region_name=region) as sqs:
                response = await sqs.send_message(
                    QueueUrl=GT_SQS_QUEUE_URL,
                    MessageBody=to_executor.model_dump_json(),
                )
            aiologger_logger.info(f"Message sent to SQS: {response['MessageId']}")
            logger_var.reset(token)
        except Exception as e:
            aiologger_logger.error(f"Unexpected error occured: {e}")
            raise Exception(e)

        return response["MessageId"]
