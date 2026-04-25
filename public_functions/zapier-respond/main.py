import base64
from typing import Any

from http_request_managers.utils.http_info import HTTPMethod
from my_httpx_manager import my_httpx_manager
from pydantic import BaseModel, Field


class File(BaseModel):
    base64_content: str
    """Base64 encoded content of the file"""
    filename: str
    media_type: str


class InputDataSchema(BaseModel):
    integration_url: str
    request_id: str = Field(..., description="UUID of the request")
    response_headers: dict[str, str | list[str]] | None = None
    data: Any | None = Field(None, description="JSON data")
    file: File | None = None


class OutputDataSchema(BaseModel):
    error: str | None = None


async def main_func(input_data: InputDataSchema) -> OutputDataSchema:
    if input_data.file and input_data.data:
        raise ValueError(
            "Parameters data and file can't be used together. One of them must be empty"
        )

    data_for_json = input_data.data if input_data.data else None

    headers = []
    if input_data.response_headers:
        for name, value in input_data.response_headers.items():
            if isinstance(value, list):
                for elem in value:
                    headers.append(("Core-" + name, elem))
            else:
                headers.append(("Core-" + name, value))

    content = None
    if input_data.file:
        content = base64.b64decode(input_data.file.base64_content)
        headers.append(("Content-Type", input_data.file.media_type))

    coro = my_httpx_manager.async_request(
        # For now we rely on integration_url to be valid
        # It's fine, since we are planning to remove integration_url parameters from functions
        url=input_data.integration_url
        + f"/response?request_id={input_data.request_id}",
        method=HTTPMethod.POST,
        headers=headers,
        data_for_json=data_for_json,
        timeout=10,
        content=content,
    )

    result = await coro
    error = None
    if not result.is_success:
        try:
            error = str(result.json()["detail"])
        except Exception:
            error = result.text
    return OutputDataSchema(error=error)
