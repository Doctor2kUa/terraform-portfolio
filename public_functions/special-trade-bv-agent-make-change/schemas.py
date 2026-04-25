from pydantic import BaseModel, Field
from typing import Optional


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
        ..., description="Short reaction names (keys) with prompts (values)"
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


class InputDataSchema(BaseModel):
    """Input schema for applying operations to entities"""

    cases_list: list[Case] = Field(..., description="List of cases")
    personas_list: list[Persona] = Field(..., description="List of personas")
    evaluation_prompts_list: list[EvaluationPrompt] = Field(
        ..., description="List of evaluation prompts"
    )
    final_evaluation_prompts_list: list[FinalEvaluationPrompt] = Field(
        ..., description="List of final evaluation prompts"
    )
    operations: list["Operation"] = Field(
        ..., description="List of operations to apply"
    )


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
    """Output schema with modified entities after applying operations"""

    cases_list: list[Case] = Field(..., description="Modified list of cases")
    personas_list: list[Persona] = Field(..., description="Modified list of personas")
    evaluation_prompts_list: list[EvaluationPrompt] = Field(
        ..., description="Modified list of evaluation prompts"
    )
    final_evaluation_prompts_list: list[FinalEvaluationPrompt] = Field(
        ..., description="Modified list of final evaluation prompts"
    )
    applied_operations_count: int = Field(
        ..., description="Number of operations successfully applied"
    )
    errors: list[str] = Field(
        default_factory=list, description="List of errors encountered during operations"
    )
