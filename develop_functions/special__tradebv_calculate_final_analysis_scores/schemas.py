from enum import StrEnum
from pydantic import BaseModel, Field
from typing import Any, Literal, Optional, TypeAlias


ChatHistoryMessageType: TypeAlias = Literal["human", "ai", "system"]
available_response_structure_types = ["str", "int", "float", "bool", "list", "dict"]


class ChatHistoryMessage(BaseModel):
    message_type: ChatHistoryMessageType
    message_text: str = Field(
        ..., description="The message text to add to chat history"
    )
    audio_file_url: str = Field(..., description="Audio url ")
    created_at: str = Field(..., description="Created at datetime in iso")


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
    evaluation_prompt_model_name: str
    final_evaluation_prompt_model_name: str


class Persona(BaseModel):
    """Schema for persona"""

    id: int
    case_id: int
    name: str
    voice: str = "alloy"
    is_draft: bool = False
    persona_description: str
    goal_description: str
    emotions: dict[str, dict[str, str]] = Field(
        ...,
        description="Emotions with description and image URL, e.g. {'angry': {'description': 'What it is', 'image': 'https://.../angry.jpg'}}",
    )
    reactions: list[dict[str, str]] = Field(
        ...,
        description="Reactions with description and image URL, e.g. {'angry': {'description': 'What it is', 'image': 'https://.../angry.jpg'}}",
    )
    actions: dict[str, str] = Field(
        ..., description="Short action names (keys) with descriptions (values)"
    )


class EvaluationPrompt(BaseModel):
    """Schema for evaluation prompt"""

    id: int
    name: str
    main_prompt: str
    aspects_categories_prompts: dict[str, str] = Field(
        ..., description="Aspect categories with their prompts"
    )
    is_draft: bool = False


class FinalEvaluationPrompt(BaseModel):
    """Schema for final evaluation prompt"""

    id: int
    prompt: str
    is_draft: bool = False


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


class ChatData(BaseModel):
    id: int
    user_id: str
    name: str
    analysis_file_url: str | None = None
    recording_file_url: str | None = None
    case_id: int
    is_prompt_adjust_chat: bool = False
    total_score: int | None = None
    duration_seconds: int | None = None


class InputDataSchema(BaseModel):
    chat_data: ChatData = Field(..., description="Chat data")
    chat_history: list[ChatHistoryMessage] = Field(..., description="Chat history list")
    final_analysis: str | dict = Field(..., description="Final analysis text")
    sections_analysis: list[dict | str | Any] = Field(
        ..., description="List of sections analysis"
    )
    analysis_file_url: str | None = Field(
        None, description="Analysis file url. EXECUTOR_FILE_URL"
    )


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


class FeedbackSchema(BaseModel):
    strong_points: list[str] = Field(..., description="List of strong points")
    weak_points: list[str] = Field(..., description="List of weak points")


class StatisticsSchema(BaseModel):
    messages_num: int = Field(..., description="Number of messages in chat history")
    min_response_time: float = Field(
        ..., description="Minimum response time in seconds"
    )
    voice_messages_using_percentage: float = Field(
        ..., description="Percentage of voice messages"
    )
    non_verbal_actions_count: int = Field(
        ..., description="Count of non-verbal actions"
    )


class LLMResponseSchema(BaseModel):
    reasoning: str = Field(..., description="LLM reasoning before writing response")
    duration_seconds: int = Field(..., description="Duration in seconds")
    scores: dict[str, int] = Field(..., description="Scores for different categories")
    total_score: int = Field(..., description="Total score")
    total_score_description: str = Field(..., description="Description of total score")
    feedback: FeedbackSchema = Field(
        ..., description="Feedback with strong and weak points"
    )


class OutputAnalysisSchema(BaseModel):
    reasoning: str = Field(..., description="LLM reasoning before writing response")
    duration_seconds: int = Field(..., description="Duration in seconds")
    scores: dict[str, int] = Field(..., description="Scores for different categories")
    total_score: int = Field(..., description="Total score")
    total_score_description: str = Field(..., description="Description of total score")
    statistics: StatisticsSchema = Field(..., description="Calculated statistics")
    feedback: FeedbackSchema = Field(
        ..., description="Feedback with strong and weak points"
    )


class OutputDataSchema(BaseModel):
    analysis: OutputAnalysisSchema = Field(..., description="Analysis data")
    chat_data: ChatData = Field(..., description="Chat data")
