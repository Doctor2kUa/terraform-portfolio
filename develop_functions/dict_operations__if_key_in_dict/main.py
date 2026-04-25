from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(..., description="Dictionary to check key in")
    key: str = Field(..., description="Key to check existence in dictionary")


class OutputDataSchema(BaseModel):
    result: bool = Field(
        ..., description="True if key is in dictionary, False otherwise"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Check if key in dictionary"""
    res = data.key in data.dictionary
    return OutputDataSchema(result=res)
