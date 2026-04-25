from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(..., description="Dictionary to get values from")


class OutputDataSchema(BaseModel):
    values: list[Any] = Field(..., description="List of values from the dictionary")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Get values from the dictionary"""
    res = list(data.dictionary.values())
    return OutputDataSchema(values=res)
