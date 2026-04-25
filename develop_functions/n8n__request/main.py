import base64
import json
from enum import StrEnum
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse
from uuid import uuid4

from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from pydantic import BaseModel, Field


class File(BaseModel):
    base64_content: str
    """Base64 encoded content of the file"""
    filename: str
    media_type: str


class InputDataSchema(BaseModel):
    url: str
    method: str = "get"
    query_params: dict[str, str | list[str]] | None = None
    headers: dict[str, str | list[str]] | None = None
    data: Any | None = Field(None, description="JSON data")
    files: dict[str, File | list[File]] | None = None
    timeout: int = 30


class OutputDataSchema(BaseModel):
    status_code: int
    response_headers: dict[str, str | list[str]] | None = None
    text: str | None = None
    data: Any | None = Field(
        None,
        description="If JSON is returned in the response, contains this JSON. Can be str, int, float, dict or list.",
    )
    file: File | None = None


SUPPORTED_METHODS = {"get", "post", "put", "patch", "delete"}


class ResponseMediaTypePrefixes(StrEnum):
    Text = "text"
    Json = "application/json"
    Application = "application"
    Image = "image"
    Audio = "audio"
    Video = "video"
    Font = "font"


class ProcessedBody(BaseModel):
    text: str | None = None
    data: Any | None = None
    file: File | None = None


def get_media_type(content_type: str):
    media_type = content_type.split(";")[0].strip().lower()
    return media_type.split(" ")[0]


def process_body(content_type: str | None, body: bytes) -> ProcessedBody:
    if content_type:
        media_type = get_media_type(content_type)
    else:
        media_type = ResponseMediaTypePrefixes.Text

    if media_type.startswith(ResponseMediaTypePrefixes.Text):
        # We only support UTF-8 for now
        return ProcessedBody(text=body.decode("utf-8", errors="replace"))
    if media_type.startswith(ResponseMediaTypePrefixes.Json):
        if body == b"":
            return ProcessedBody()
        # We only support UTF-8 for now
        json_str = body.decode("utf-8", errors="replace")
        try:
            json_loaded = json.loads(json_str)
        except json.JSONDecodeError:
            raise ValueError(f"The request returned invalid JSON\n{json_str}")
        return ProcessedBody(data=json_loaded)
    if (
        media_type.startswith(ResponseMediaTypePrefixes.Application)
        or media_type.startswith(ResponseMediaTypePrefixes.Image)
        or media_type.startswith(ResponseMediaTypePrefixes.Audio)
        or media_type.startswith(ResponseMediaTypePrefixes.Video)
        or media_type.startswith(ResponseMediaTypePrefixes.Font)
    ):
        file = base64.b64encode(body).decode("utf-8")
        filename = str(uuid4())
        return ProcessedBody(
            file=File(base64_content=file, filename=filename, media_type=media_type)
        )
    else:
        return ProcessedBody(text=body.decode("utf-8", errors="replace"))


async def main_func(input_data: InputDataSchema) -> OutputDataSchema:
    method = input_data.method.lower()
    if method not in SUPPORTED_METHODS:
        raise ValueError(
            f"The method {input_data.method} is not supported. Valid options are: {SUPPORTED_METHODS}"
        )

    n8n_url = input_data.url
    if input_data.query_params:
        parsed_url = urlparse(input_data.url, allow_fragments=True)
        query_params_in_url = parse_qs(parsed_url.query)
        additional_query_params = {}
        for name, value in input_data.query_params.items():
            if isinstance(value, list):
                additional_query_params[name] = value
            else:
                additional_query_params[name] = [value]
        all_query_params = {**query_params_in_url, **additional_query_params}
        query_params_str = urlencode(all_query_params, doseq=True)
        new_parsed_url = parsed_url._replace(query=query_params_str)
        n8n_url = urlunparse(new_parsed_url)

    data_for_json = None
    form_data = None
    file_fields = []
    if input_data.files:
        error = (
            f"When files are provided, the request is sent as a multipart/form-data. "
            "The data is interpreted as fields of the form. \n"
            "Therefore data must be dict with str keys and values having primitive types: int, float, bool, str, None"
        )
        if input_data.data is not None and not isinstance(input_data.data, dict):
            raise ValueError(error)
        if input_data.data:
            for name, value in input_data.data.items():
                if not isinstance(value, (int, float, bool, str, type(None))):
                    raise ValueError(error)
        form_data = input_data.data

        for field_name, file_or_files in input_data.files.items():
            if not isinstance(file_or_files, list):
                files = [file_or_files]
            else:
                files = file_or_files
            for file in files:
                file_content = base64.b64decode(file.base64_content)
                file_fields.append(
                    (field_name, (file.filename, file_content, file.media_type))
                )
    else:
        data_for_json = input_data.data

    headers = []
    if input_data.headers:
        for name, values_or_value in input_data.headers.items():
            if isinstance(values_or_value, list):
                for value in values_or_value:
                    headers.append((name, value))
            else:
                headers.append((name, values_or_value))

    coro = httpx_manager.async_request(
        url=n8n_url,
        method=HTTPMethod[input_data.method.upper()],
        headers=headers,
        data_for_json=data_for_json,
        data=form_data,
        timeout=input_data.timeout,
        files=file_fields,
    )

    result = await coro
    status_code = result.status_code
    response_multi_headers: dict[str, list[str]] = {}
    for name, value in result.headers.multi_items():
        if name in response_multi_headers:
            response_multi_headers[name].append(value)
        else:
            response_multi_headers[name] = [value]
    response_headers: dict[str, str | list[str]] = {}
    for name, value in result.headers.items():
        if len(value) > 1:
            response_headers[name] = value
        else:
            response_headers[name] = value[0]

    processed_body = process_body(result.headers.get("content-type"), result.content)
    return OutputDataSchema(
        status_code=status_code,
        response_headers=response_headers,
        text=processed_body.text,
        data=processed_body.data,
        file=processed_body.file,
    )
