from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] | None = Field(
        None, description="Dictionary to get keys from"
    )


class OutputDataSchema(BaseModel):
    keys: list[Any] = Field(..., description="List of keys from the dictionary")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Get keys from the dictionary"""
    dct = data.dictionary or {}
    res = list(dct.keys())
    return OutputDataSchema(keys=res)
