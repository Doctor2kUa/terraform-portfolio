from typing import Any

from pydantic import BaseModel, Field
from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod


class InputDataSchema(BaseModel):
    url: str
    method: HTTPMethod
    headers: dict[str, Any] | None = None
    params: dict[str, Any] | None = None
    payload: dict[str, Any] | None = None


class OutputDataSchema(BaseModel):
    was_sent: bool
    response: str


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Send request to any url"""
    try:
        response = await httpx_manager.async_request(
            method=data.method,
            url=data.url,
            headers=data.headers,
            params=data.params,
            data_for_json=data.payload,
        )
        response.raise_for_status()
        return OutputDataSchema(was_sent=True, response=response.text)
    except Exception as e:
        return OutputDataSchema(was_sent=False, response=str(e))
