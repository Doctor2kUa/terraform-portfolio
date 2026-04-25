from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary to get items if value contains key"
    )
    key: Any = Field(..., description="Key to check within dictionary values")


class OutputDataSchema(BaseModel):
    dictionary: dict = Field(
        ..., description="Dictionary with items where value contains specified key"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Get items from dictionary if value contains specified key"""
    res = {
        k: v
        for k, v in data.dictionary.items()
        if isinstance(v, dict) and data.key in v
    }
    return OutputDataSchema(dictionary=res)
