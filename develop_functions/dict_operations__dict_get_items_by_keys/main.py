from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] | None = Field(
        None, description="Dictionary to get items from"
    )
    keys: list = Field(..., description="Keys to retrieve items for")


class OutputDataSchema(BaseModel):
    dictionary: dict = Field(
        ..., description="Dictionary with items corresponding to specified keys"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Gets items from dictionary by keys."""
    dct = data.dictionary or {}
    res = {k: v for k, v in dct.items() if k in data.keys}
    return OutputDataSchema(dictionary=res)
