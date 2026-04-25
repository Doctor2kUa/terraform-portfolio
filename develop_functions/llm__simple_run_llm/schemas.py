from enum import StrEnum
from typing import Any, Literal, TypeAlias

from pydantic import BaseModel, Field

ChatHistoryMessageType: TypeAlias = Literal["human", "ai", "system"]
available_response_structure_types = ["str", "int", "float", "bool", "list", "dict"]


class LLMModels(StrEnum):
    DEFAULT = "gpt-4.1"
    # OpenAI
    GPT_OPENAI_4_1 = "gpt-4.1"
    GPT_OPENAI_4_O = "gpt-4o"
    GPT_OPENAI_4_O_MINI = "gpt-4o-mini"
    GPT_OPENAI_4_TURBO = "gpt-4-turbo"
    GPT_OPENAI_3_5 = "gpt-3.5-turbo"
    GPT_OPENAI_O1 = "o1-preview"
    GPT_OPENAI_O1_MINI = "o1-mini"

    @classmethod
    def get_key(cls, value: str) -> str:
        for k, v in cls.__members__.items():
            if v == value:
                return k
        raise ValueError(f"No key found for value: {value}")


class ChatHistoryMessage(BaseModel):
    message_type: ChatHistoryMessageType
    content: str | list[dict]


class AuthSettings(BaseModel):
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    azure_openai_api_key: str | None = None
    xai_api_key: str | None = Field(
        None, description="x.ai (former Twitter) API key. Current product is Grok."
    )
    google_api_key: str | None = None
    deepseek_api_key: str | None = None
    mistral_api_key: str | None = None
    qwen_api_key: str | None = None

    # Azure settings
    azure_endpoint: str | None = None
    azure_deployment: str | None = None
    azure_api_version: str | None = None


class InputDataSchema(BaseModel):
    command: str = Field(..., description="The command to run")
    role_description: str | None = Field(
        None, description="Role description for the llm (first system prompt)"
    )
    user_message: str | None = Field(
        None,
        description="User message to add to chat history. Pass None if you don't want to add a user message",
    )
    chat_history: list[ChatHistoryMessage] | None = Field(
        None,
        description="Chat history for the llm (goes after the first system prompt)",
    )
    model_name: LLMModels = Field(
        LLMModels.DEFAULT, description="Name of the LLM model to use"
    )
    openai_api_key: str | None = Field(description="OpenAI API key")
    response_structure: dict[str, Any] | None = Field(
        None,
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


class OutputDataSchema(BaseModel):
    response: str | dict = Field(
        ...,
        description="The response from the model. String for regular responses, dict for structured responses",
    )
    chat_history: list[ChatHistoryMessage]
