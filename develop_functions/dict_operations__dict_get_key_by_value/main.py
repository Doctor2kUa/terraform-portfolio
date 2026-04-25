from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary to get key by value"
    )
    value: Any = Field(..., description="Value to retrieve key for")
    default_value: Any = Field(None, description="Default value if value is not found")


class OutputDataSchema(BaseModel):
    key: Any = Field(..., description="Key from dictionary by value or default value")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Get key from dictionary by value or default value"""
    for key, val in data.dictionary.items():
        if val == data.value:
            res = key
            break
    else:
        res = data.default_value
    return OutputDataSchema(key=res)
