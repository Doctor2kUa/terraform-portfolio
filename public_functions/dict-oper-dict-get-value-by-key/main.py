from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary to get key by value"
    )
    key: Any = Field(..., description="Key to retrieve value for")
    default_value: Any = Field(None, description="Default value if value is not found")


class OutputDataSchema(BaseModel):
    value: Any = Field(..., description="Key from dictionary by value or default value")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Get key from dictionary by key or default value"""
    res = data.dictionary.get(data.key, data.default_value)
    return OutputDataSchema(value=res)
