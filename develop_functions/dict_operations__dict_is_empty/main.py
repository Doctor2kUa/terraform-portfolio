from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(..., description="Dictionary to check if empty")


class OutputDataSchema(BaseModel):
    result: bool = Field(
        ..., description="True if dictionary is empty, False otherwise"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Check if dictionary is empty"""
    res = len(data.dictionary) == 0
    return OutputDataSchema(result=res)
