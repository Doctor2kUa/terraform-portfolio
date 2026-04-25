from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    integration_url: str = Field(
        ..., description="Realtime integration url to domain, ex: http://127.0.0.1:8002"
    )
    session_id: str | int = Field(..., description="Session id or chat id")


class OutputDataSchema(BaseModel):
    is_sent: bool
    error: str | None = None


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    try:
        request_url_base = data.integration_url
        if not request_url_base.endswith("/"):
            request_url_base += "/"
        request_url = request_url_base + "close_connection"

        data_dict = {"session_id": data.session_id}
        response = await httpx_manager.async_request(
            method=HTTPMethod.POST,
            url=request_url,
            data_for_json=data_dict,
            headers={"Content-Type": "application/json"},
        )
        response.raise_for_status()
    except Exception as e:
        return OutputDataSchema(is_sent=False, error=f"Error in data: {e}")
    return OutputDataSchema(is_sent=True)
