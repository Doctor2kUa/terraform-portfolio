from typing import Any, Literal, TypeAlias

from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from pydantic import BaseModel, Field

ChatHistoryMessageType: TypeAlias = Literal["human", "ai", "system"]
available_response_structure_types = ["str", "int", "float", "bool", "list", "dict"]


class ChatHistoryMessage(BaseModel):
    message_type: ChatHistoryMessageType
    content: str


class InputDataSchema(BaseModel):
    integration_url: str = Field(
        ..., description="Realtime integration url to domain, ex: http://127.0.0.1:8002"
    )
    session_id: str | int
    update_type: Literal[
        "add_message_to_history",
        "start_dialog",
    ] = Field(..., description="Type of update to send to the vendor")
    message: ChatHistoryMessage | Any = Field(
        ...,
        description="Message to send to the vendor. Can be chat history message or instructions (in case of start_dialog)",
    )


class OutputDataSchema(BaseModel):
    is_sent: bool
    error: str | None = None


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Get or Create realtime session"""
    try:
        request_url_base = data.integration_url
        if not request_url_base.endswith("/"):
            request_url_base += "/"
        request_url = request_url_base + "session_update"

        data_dict = data.model_dump(exclude={"integration_url"})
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
