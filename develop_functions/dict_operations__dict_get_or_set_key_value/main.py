from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary to get or set key value"
    )
    key: str = Field(..., description="Key to retrieve or set in dictionary")
    value: Any = Field(..., description="Value to set if key is not found")


class OutputDataSchema(BaseModel):
    key_value: dict[Any, Any] = Field(
        ..., description="Dictionary with key value set if not before"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Get or set key value in the dictionary"""
    dct = data.dictionary
    if data.key not in dct:
        dct[data.key] = data.value
    return OutputDataSchema(key_value=dct)
