from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary to remove items from"
    )
    keys: list[Any] = Field(..., description="Keys to remove from the dictionary")


class OutputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary without specified keys"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Remove specified keys from the dictionary"""
    res = {k: v for k, v in data.dictionary.items() if k not in data.keys}
    return OutputDataSchema(dictionary=res)
