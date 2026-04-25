from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    keys: list[Any] = Field(..., description="List of keys")
    values: list[Any] = Field(..., description="List of values")


class OutputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Created dictionary from keys and values"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Create dictionary from lists of keys and values"""
    if len(data.keys) != len(data.values):
        raise ValueError("The keys and values lists must be of the same length")
    res = dict(zip(data.keys, data.values, strict=False))
    return OutputDataSchema(dictionary=res)
