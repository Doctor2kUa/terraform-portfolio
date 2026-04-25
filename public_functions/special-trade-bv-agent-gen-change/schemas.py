from datetime import datetime
from enum import StrEnum
from pydantic import BaseModel, Field
from typing import Dict, Literal, Optional, TypeAlias


ChatHistoryMessageType: TypeAlias = Literal["human", "ai", "system"]
available_response_structure_types = ["str", "int", "float", "bool", "list", "dict"]


class ChatHistoryMessage(BaseModel):
    message_type: ChatHistoryMessageType
    content: str | list[dict]


class Case(BaseModel):
    """Schema for case"""

    id: int
    title: str
    prompt: str
    intro_text: str
    original_case_id: Optional[int] = None
    evaluation_prompt_id: int
    final_evaluation_prompt_id: int
    is_draft: bool = False
    evaluation_prompt_model_name: str = "gpt-4.1"
    final_evaluation_prompt_model_name: str = "gpt-4.1"
    created_at: Optional[datetime] = Field(default=None)


class Persona(BaseModel):
    """Schema for persona"""

    id: int
    case_id: int
    name: str
    role: str = ""  # Role in the organization
    voice: str = "alloy"  # OpenAI TTS voice
    avatar_base_url: Optional[str] = None
    is_draft: bool = False
    persona_description: str
    goal_description: str
    emotions: dict[str, dict[str, Optional[str]]] = Field(
        default_factory=dict, description="Emotions with description and image_url"
    )
    reactions: list[dict[str, str]] = Field(
        default_factory=list,
        description="Reactions with name, description, prompt, selection_logic",
    )
    actions: dict[str, str] = Field(
        default_factory=dict, description="Actions as key-value pairs"
    )
    created_at: Optional[datetime] = Field(default=None)


class EvaluationPrompt(BaseModel):
    """Schema for evaluation prompt"""

    id: int
    name: str
    main_prompt: str
    categories_prompts: Dict[str, str] = Field(..., description="Category prompts")
    is_draft: bool = False


class FinalEvaluationPrompt(BaseModel):
    """Schema for final evaluation prompt"""

    id: int
    name: str
    prompt: str
    is_draft: bool = False


# Feedback schemas (if needed in this function)
class Feedback(BaseModel):
    """Schema for feedback"""

    id: str
    user_id: str
    page: str
    has_accepted_grade: bool
    case_id: Optional[int] = None
    persona_id: Optional[int] = None
    chat_id: Optional[int] = None
    text: str
    screenshot_url: Optional[str] = None
    status: str = "pending"
    admin_notes: Optional[str] = None
    created_at: Optional[datetime] = None
    source: Optional[str] = None


class UIInputData(BaseModel):
    user_input: str = Field(..., description="User input")
    case_id: int = Field(..., description="Case ID")
    persona_id: int = Field(..., description="Persona ID")
    evaluation_prompt_id: int = Field(..., description="Evaluation prompt ID")
    final_evaluation_prompt_id: int = Field(
        ..., description="Final evaluation prompt ID"
    )
    user_case_id: int = Field(..., description="Case ID")
    user_persona_id: int = Field(..., description="Persona ID")
    chat_history: list[ChatHistoryMessage] = Field(
        default_factory=list, description="Chat history messages"
    )
    master_prompt: str = Field(..., description="Master prompt")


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


class LangSmithAuth(BaseModel):
    """LangSmith authentication and configuration settings"""

    api_key: str | None = Field(None, description="LangSmith API key")
    project: str | None = Field(None, description="LangSmith project name")
    endpoint: str | None = Field(None, description="LangSmith API endpoint (optional)")
    session_name: str | None = Field(
        None, description="Session name for tracing (optional)"
    )
    user_id: str | None = Field(None, description="User ID for tracing (optional)")
    metadata: dict[str, str] = Field(
        default_factory=dict, description="Additional metadata for tracing"
    )


class InputDataSchema(BaseModel):
    ui_input_data: UIInputData = Field(..., description="UI input data")
    cases_list: list[Case] = Field(..., description="List of cases")
    personas_list: list[Persona] = Field(..., description="List of personas")
    evaluation_prompts_list: list[EvaluationPrompt] = Field(
        ...,
        description="List of evaluation prompts",
    )
    final_evaluation_prompts_list: list[FinalEvaluationPrompt] = Field(
        ...,
        description="List of final evaluation prompts",
    )
    auth: AuthSettings = Field(..., description="Authentication settings")
    langsmith_auth: LangSmithAuth = Field(
        ..., description="LangSmith authentication and tracing settings"
    )
    model: LLMModels = Field(..., description="LLM model")
    backend_url: str = Field(..., description="Backend URL where to send the results")


class ChangeItem(BaseModel):
    """Schema for individual change item"""

    entity: str = Field(
        ...,
        description="Entity type: case | persona | evaluation_prompt | final_evaluation_prompt",
    )
    entity_id: int = Field(..., description="Entity ID")
    field: str = Field(..., description="Field name to change")
    old_value: str | int | None = Field(..., description="Old value")
    new_value: str | int = Field(..., description="New value")


class Operation(BaseModel):
    """Schema for operation/change to be performed"""

    operation: str = Field(..., description="Operation type: add | remove | replace")
    entity: str = Field(
        ...,
        description="Entity type: case | persona | evaluation_prompt | final_evaluation_prompt",
    )
    entity_id: int = Field(..., description="Entity ID")
    field: str = Field(..., description="Field name to change")
    old_value: str | int | None = Field(
        None, description="Old value (for replace operations)"
    )
    new_value: str | int | None = Field(
        None, description="New value (for add/replace operations)"
    )


class OutputDataSchema(BaseModel):
    response_to_ui: str = Field(..., description="Response message to UI")
    chat_history: list[ChatHistoryMessage] = Field(
        default_factory=list, description="Updated chat history"
    )
    operations: list[Operation] = Field(
        default_factory=list, description="List of operations to perform"
    )
    best_practices: str = Field(
        default_factory=str, description="Best practices for prompt composition"
    )
