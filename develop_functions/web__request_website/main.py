from typing import Any, Dict, Literal, Optional
from urllib.parse import quote, urlencode

import httpx
from fake_useragent import UserAgent
from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from pydantic import BaseModel, Field

RESPONSE_DATA_TYPE = Literal["text", "json", "status_code", "headers", "content"]


class InputDataSchema(BaseModel):
    url: str = Field(
        ..., description="The URL of the website or web resource to request."
    )
    method: Literal["get", "post", "put"] = Field(
        "get", description="The HTTP method to use for the request."
    )
    headers: Optional[Dict[str, Any]] = Field(
        None, description="The headers to include in the request."
    )
    data: Optional[Dict[str, Any]] = Field(
        None, description="The data to include in the request."
    )
    expected_response_type: RESPONSE_DATA_TYPE = Field(
        "json", description="The type of the expected response."
    )
    query_params: Optional[Dict[str, Any]] = Field(
        None, description="The query parameters to include in the request."
    )
    timeout: int = Field(10, description="The timeout in seconds for the request.")
    should_raise_error: bool = Field(
        False, description="Whether to raise an error if the request fails."
    )


class OutputDataSchema(BaseModel):
    response: Any = Field(
        ..., description="The response from the website or None if an error occurred."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """
    Requests a website or any web resource and returns the result or None in case of an error.
    """
    login = None
    password = None
    params = data.data or {}
    headers = data.headers or {}
    headers = {
        "User-Agent": UserAgent().random,
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9,ru;q=0.8",
        **headers,
    }
    if "login" in params and "password" in params:
        login = params["login"]
        password = params["password"]
        del params["login"]
        del params["password"]

    if data.query_params is not None:

        query_string = urlencode(data.query_params, quote_via=quote)
        data.url = f"{data.url}?{query_string}"

    coro = httpx_manager.async_request(
        url=data.url,
        method=HTTPMethod[data.method.upper()],
        data_for_json=params,
        headers=headers,
        login=login,
        password=password,
        timeout=data.timeout,
    )

    try:
        res = await coro
        match data.expected_response_type:
            case "text":
                res = res.text
            case "json":
                res = res.json()
            case "status_code":
                res = res.status_code
            case "headers":
                res = res.headers
            case "content":
                res = res.content
    except httpx.HTTPStatusError as e:
        if data.should_raise_error:
            raise
        print(f"Error requesting website. {data.url=} Error: {e.response.text}.")
        res = None

    return OutputDataSchema(response=res)
