from enum import StrEnum

from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from pydantic import BaseModel, Field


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

    @classmethod
    def get_key(cls, value: str) -> str:
        for k, v in cls.__members__.items():
            if v == value:
                return k
        raise ValueError(f"No key found for value: {value}")


class AuthSettings(BaseModel):
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    azure_openai_api_key: str | None = None

    # Azure settings
    azure_endpoint: str | None = None
    azure_deployment: str | None = None
    azure_api_version: str | None = None


class MCPSettings(BaseModel):
    # slack
    slack_token: str | None = None
    slack_team_id: str | None = None
    # supabase
    supabase_project_id: str | None = None
    supabase_service_key: str | None = None
    supabase_management_key: str | None = None
    # google
    google_access_token: str | None = None


class InputDataSchema(BaseModel):
    chat_id: str | None = Field(None, description="Chat ID")
    additional_instructions_to_llm: str | None = Field(
        None, description="Additional instructions to the LLM"
    )
    integration_url: str = Field(..., description="Integration URL")
    query: str = Field(..., description="Query to be executed")
    service_to_use: str = Field("all", description="Service to use")
    llm_model: LLMModels = Field(..., description="LLM model to use")
    llm_auth: AuthSettings = Field(..., description="Authentication settings")
    mcp_auth: dict = Field(..., description="Authentication settings")  # MCPSettings


class OutputDataSchema(BaseModel):
    response: str = Field(..., description="The response from the agent")
    elapsed_time: float = Field(..., description="The time it took to run the agent")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Send request for the agent to perform an action in any service"""
    try:
        request_url_base = data.integration_url
        if not request_url_base.endswith("/"):
            request_url_base += "/"
        request_url = request_url_base + "mcp-input"

        data_dict = data.model_dump(exclude={"integration_url"})
        response = await httpx_manager.async_request(
            method=HTTPMethod.POST,
            url=request_url,
            data_for_json=data_dict,
            headers={"Content-Type": "application/json"},
        )
        response.raise_for_status()
        res = response.json()
        return OutputDataSchema(
            response=res["response"], elapsed_time=res["elapsed_time"]
        )
    except Exception as e:
        return OutputDataSchema(response=f"Error in data: {e}", elapsed_time=0)
