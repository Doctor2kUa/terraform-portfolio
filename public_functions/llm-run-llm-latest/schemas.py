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
    # OpenAIAzure
    GPT_AZURE_4_1 = "azure-gpt-4.1"
    GPT_AZURE_4_O = "azure-gpt-4o"
    GPT_AZURE_4_O_MINI = "azure-gpt-4o-mini"
    GPT_AZURE_4_TURBO = "azure-gpt-4-turbo"
    GPT_AZURE_3_5 = "azure-gpt-3.5-turbo"
    GPT_AZURE_O1 = "azure-o1-preview"
    GPT_AZURE_O1_MINI = "azure-o1-mini"
    # Anthropic
    CLAUDE_SONNET_3_7 = "claude-3-7-sonnet-latest"
    CLAUDE_SONNET_3_5 = "claude-3-5-sonnet-latest"
    CLAUDE_SONNET_3 = "claude-3-sonnet-20240229"
    CLAUDE_HAIKU_3_5 = "claude-3-5-haiku-latest"
    CLAUDE_HAIKU_3 = "claude-3-haiku-20240307"
    CLAUDE_OPUS_3 = "claude-3-opus-20240229"
    # Deepseek
    DEEPSEEK_V3 = "deepseek-chat"
    DEEPSEEK_R1 = "deepseek-reasoner"
    # Gemini
    GEMINI_FLASH_2_5 = "gemini-2.5-flash-preview-04-17"
    GEMINI_PRO_2_5 = "gemini-2.5-pro-preview-03-25"
    GEMINI_FLASH_2_0 = "gemini-2.0-flash"
    GEMINI_FLASH_LITE_2_0 = "gemini-2.0-flash-lite"
    GEMINI_FLASH_1_5 = "gemini-1.5-flash"
    GEMINI_FLASH_8B = "gemini-1.5-flash-8b"
    GEMINI_PRO_1_5 = "gemini-1.5-pro"
    # Grok
    GROK_3_LATEST = "grok-3-latest"
    GROK_3_FAST_LATEST = "grok-3-fast-latest"
    GROK_3_MINI_LATEST = "grok-3-mini-latest"
    GROK_3_MINI_FAST_LATEST = "grok-3-mini-fast-latest"
    GROK_2_IMAGE_LATEST = "grok-2-image-latest"
    GROK_2_VISION_LATEST = "grok-2-vision-latest"
    # Mistral
    MISTRAL_MEDIUM_3_1 = "mistral-medium-2508"
    MISTRAL_MEDIUM_1_2 = "magistral-medium-2509"
    MISTRAL_MEDIUM_3 = "mistral-medium-2505"
    MISTRAL_LARGE_2_1 = "mistral-large-2411"
    MISTRAL_SMALL_2 = "mistral-small-2407"
    # Qwen
    QWEN_VL_MAX = "qwen-vl-max-latest"
    QWEN_PLUS = "qwen-plus"
    QWEN_WAN = "wan"

    @classmethod
    def get_key(cls, value: str) -> str:
        for k, v in cls.__members__.items():
            if v == value:
                return k
        raise ValueError(f"No key found for value: {value}")


class FileBase64Schema(BaseModel):
    file_base64: str
    extension: Literal["pdf", "doc", "docx", "png", "jpeg", "jpg", "gif", "webp"]


class StreamingCallbackSchema(BaseModel):
    response: str = Field(..., description="The response from the model")
    chunk_number: int = Field(..., description="The number of the chunk in the order")
    streaming_status: Literal["start", "stop", "in_progress"] = Field(
        ..., description="The status of the stream"
    )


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
    qwen_api_key: str | None = Field(
        None, description="Alibaba Cloud qwen API key for Qwen models"
    )

    # Azure settings
    azure_endpoint: str | None = None
    azure_deployment: str | None = None
    azure_api_version: str | None = None


class InputDataSchema(BaseModel):
    command: str = Field(..., description="The command to run")
    variables: dict[str, Any] = Field(
        None,
        description=(
            "Variables to pass to the command OR response schema."
            "Ex: command - 'Your name is {name}'. variables: {'name': 'John Doe'}."
            "You can pass as many variables as you want - the command and response_structure will be executed with them"
        ),
    )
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
    temperature: float = Field(
        0, description="Temperature for the LLM model", ge=0, le=1
    )
    should_wait_when_rate_limit_exceeded: bool = Field(
        False, description="Whether to wait when rate limit is exceeded"
    )
    should_add_human_ai_msgs_to_chat_history: bool = Field(
        True, description="Whether to add human and ai messages to chat history"
    )
    auth: AuthSettings = Field(..., description="Authentication settings")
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
    max_requests_trials: int = Field(
        1, description="Maximum number of requests trials in case of failure"
    )
    streaming_callback_url: str | None = Field(
        None,
        description=(
            "Streaming URL where you want to receive response in chunks in real time."
            "If you don't provide it, response will not be streamed\n"
            f"Json schema of callback: {StreamingCallbackSchema.model_json_schema()}"
        ),
    )
    files_base64: list[FileBase64Schema] | None = Field(
        None, description="List of base64 encoded files"
    )


class OutputDataSchema(BaseModel):
    response: str | dict = Field(
        ...,
        description="The response from the model. String for regular responses, dict for structured responses",
    )
    chat_history: list[ChatHistoryMessage]
