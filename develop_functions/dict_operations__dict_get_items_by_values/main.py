from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary to get items by values"
    )
    values: list = Field(..., description="Values to retrieve items for")


class OutputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary with items with specified values"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Returns dictionary with items with specified values"""
    res = {k: v for k, v in data.dictionary.items() if v in data.values}
    return OutputDataSchema(dictionary=res)
