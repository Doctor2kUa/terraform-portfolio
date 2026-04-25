from enum import StrEnum
from typing import Any

from main import InputDataSchema, OutputDataSchema  # will be taken from user files
from pydantic import BaseModel, Field


class MetaDataSchema(BaseModel):
    step_uid: str = Field(
        ..., description="Unique task id. Provided in input data package"
    )
    logs: list[dict[str, Any]] = Field(
        default_factory=list,
        description="Logs that were logged during the function execution",
    )
    error: str | None = Field(None, description="Error message if any")


class FunctionTestCasesDataSchema(BaseModel):
    title: str
    description: str
    args_data: dict[str, Any] = Field(default_factory=dict)
    returns_data: dict[str, Any] = Field(default_factory=dict)


class FunctionInfoSchema(BaseModel):
    description: str
    input_parameters: dict
    output_parameters: dict
    test_cases: list[FunctionTestCasesDataSchema]


class JsonResponse(BaseModel):
    status_code: int
    content: Any


class InputPackageSchema(BaseModel):
    input_data: InputDataSchema | None
    meta_data: MetaDataSchema
    extra_data: dict[Any, Any] | None = None


class ToExecutorDataFromTypes(StrEnum):
    FUNCTION = "FUNCTION"
    INTEGRATION = "INTEGRATION"


class OutputPackageSchema(BaseModel):
    output_data: OutputDataSchema | None
    meta_data: MetaDataSchema
    extra_data: dict[Any, Any] | None = None


class ToExecutor(BaseModel):
    data: OutputPackageSchema
    from_: ToExecutorDataFromTypes
