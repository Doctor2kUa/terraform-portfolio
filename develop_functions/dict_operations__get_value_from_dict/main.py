from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(..., description="Dictionary to get value from")
    key: str = Field(..., description="Key to retrieve from dictionary")
    default_value: Any = Field(None, description="Default value if key is not found")


class OutputDataSchema(BaseModel):
    value: Any = Field(..., description="Value from dictionary by key or default value")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Get value from the dictionary by key or default value"""
    res = data.dictionary.get(data.key, data.default_value)
    return OutputDataSchema(value=res)
