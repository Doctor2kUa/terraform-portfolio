from typing import Optional
from pydantic import BaseModel, Field

from schemas import (
    Case,
    Persona,
    LLMModels,
    AuthSettings,
    Operation,
)
from typing import Optional

from schemas import (
    InputDataSchema,
    Operation,
)
from pydantic import BaseModel, Field
from typing import Optional

from langchain_core.messages import BaseMessage


class TwoStagePersonaAnalysisOutput(BaseModel):
    """Output schema for Stage 1: Persona analysis and reaction selection"""

    self_comment: str = Field(
        ..., description="Internal comment from master prompt to reaction prompt"
    )
    dialogue_context_explanation: str = Field(
        ..., description="Explanation of current dialogue context"
    )
    selected_reaction: str = Field(
        ..., description="Selected reaction from available persona emotions"
    )


class TwoStagePersonaResponseOutput(BaseModel):
    """Output schema for Stage 2: Persona response generation"""

    message: str = Field(..., description="Response message to user")
    indirect_context: str = Field(
        ..., description="AI narration outside dialogue with client (scene description)"
    )
    notes: str = Field(
        ..., description="AI's internal thoughts and notes for the dialogue"
    )
    emotion: str = Field(..., description="Current emotion from emotions dictionary")
    should_end_dialogue: bool = Field(
        False, description="Whether the dialogue should end"
    )


class ChatSimulationState(BaseModel):
    """State for chat simulation"""

    chat_history: list[BaseMessage] = Field(default_factory=list)
    current_turn: str = "user"  # "user" or "persona"
    message_count: int = 0
    should_end: bool = False
    user_case: Optional[Case] = None
    user_persona: Optional[Persona] = None
    persona_case: Optional[Case] = None
    persona: Optional[Persona] = None
    auth: Optional[AuthSettings] = None
    model: LLMModels = LLMModels.DEFAULT


class AgentState(BaseModel):
    """State for LangGraph agent"""

    input_data: InputDataSchema
    chat_history: list[BaseMessage] = Field(default_factory=list)
    best_practices: str = Field(default="")
    admin_approved: bool = False
    should_exit: bool = False
    next_action: str = "respond"
    tasks_completed: dict[str, bool] = Field(default_factory=dict)
    plan: str = ""
    operations: list[Operation] = Field(default_factory=list)
    simulation_chat_history: list[BaseMessage] = Field(default_factory=list)
    admin_response: str = ""
