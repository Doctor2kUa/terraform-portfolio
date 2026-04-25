from enum import StrEnum
from typing import Any, Literal, TypeAlias

from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from pydantic import BaseModel, Field

ChatHistoryMessageType: TypeAlias = Literal["human", "ai", "system"]
available_response_structure_types = ["str", "int", "float", "bool", "list", "dict"]


class ChatHistoryMessage(BaseModel):
    message_type: ChatHistoryMessageType
    content: str


class TTSVoices(StrEnum):
    ALLOY = "alloy"
    ASH = "ash"
    CORAL = "coral"
    ECHO = "echo"
    FABLE = "fable"
    ONYX = "onyx"
    NOVA = "nova"
    SAGE = "sage"
    SHIMMER = "shimmer"


class MessagePayloadBaseSchema(BaseModel):
    session_id: str | int


class ToolCallDescriptionSchema(BaseModel):
    name: str = Field(
        ...,
        description="The name of the tool. Ex: 'Summarize whole conversation'",
    )
    description: str
    response_schema: dict[str, Any] = Field(
        ...,
        description=(
            "Human-like schema or JSON schema for the response."
            f"Firstly goes type ({available_response_structure_types}). Then description."
            """
            Human-like schema example:
            {
                "response": "str. Response"
                "choose_from_list": "str. Choose from list {list_of_strings}",
                "choose_from_list_of_dicts": "dict. Choose from a list of dicts {list_of_dictionaries}"
            }
            """
            """
            JSON schema example (See https://json-schema.org/overview/what-is-jsonschema):
            {
                "title": "Generated schema for LLM",
                "type": "object",
                "properties": {
                    "response": {
                        "type": "string",
                        "description": "Response from LLM",
                    }
                },
                "required": [
                    "response"
                ],
            }
            """
        ),
    )


class MessagePayloadCreateSchema(MessagePayloadBaseSchema):
    integration_url: str
    chat_id: str
    vendor_api_key: str
    system_message: str | None = None
    temperature: float = 0.8
    voice: TTSVoices = TTSVoices.ALLOY
    chat_history: list[ChatHistoryMessage] = Field(
        default_factory=list, description="Chat history list"
    )
    tool_calls: list[ToolCallDescriptionSchema] = Field(
        default_factory=list,
        description="List of tool calls to be provided for the model",
    )
    extra_data: dict | None = Field(
        None,
        description="Any extra data that should be sent to the executor after receiving the message from Vendor",
    )


class MessagePayloadUpdateSessionSchema(MessagePayloadBaseSchema):
    update_type: Literal[
        "add_message_to_history",
        "start_dialog",
    ] = Field(..., description="Type of update to send to the vendor")
    message: ChatHistoryMessage | Any = Field(
        ..., description="Message to send to the vendor"
    )


class InputDataSchema(BaseModel):
    integration_url: str = Field(
        ..., description="Realtime integration url to domain, ex: http://127.0.0.1:8002"
    )
    vendor_integration_url: str = Field(
        ...,
        description="Other integration (ex: Whatsapp, Telegram) FULL URL, ex: http://127.0.0.1:8002/socket",
    )
    vendor_api_key: str = Field(..., description="Vendor api key, ex: OpenAI api key")
    chat_id: str
    session_id: str | None = Field(
        None, description="Session id. If not provided, it will be equal to chat_id"
    )
    system_message: str | None = None
    temperature: float = 0.8
    voice: TTSVoices = TTSVoices.ALLOY
    chat_history: list[ChatHistoryMessage] = Field(
        default_factory=list, description="Chat history list"
    )
    tool_calls: list[ToolCallDescriptionSchema] = Field(
        default_factory=list,
        description="List of tool calls to be provided for the model",
    )
    extra_data: dict | None = Field(
        None,
        description="Any extra data that should be sent to the executor after receiving the message from Vendor",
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
        request_url = request_url_base + "get_or_create_connection"

        data.session_id = data.session_id or data.chat_id
        data_dict = MessagePayloadCreateSchema(
            **{
                **data.model_dump(exclude={"integration_url"}),
                "integration_url": data.vendor_integration_url,
                "extra_data": data.extra_data or {},
            }
        ).model_dump()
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
