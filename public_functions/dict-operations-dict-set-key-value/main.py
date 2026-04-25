from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] | None = Field(
        None, description="Dictionary to set key value"
    )
    key: str = Field(..., description="Key to set in dictionary")
    value: Any = Field(..., description="Value to set for the key")


class OutputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary with updated key value"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Set the value of the specified key in the dictionary"""
    dct = data.dictionary or {}
    dct[data.key] = data.value
    return OutputDataSchema(dictionary=dct)
