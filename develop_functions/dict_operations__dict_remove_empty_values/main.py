from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary to remove empty values from"
    )


class OutputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(
        ..., description="Dictionary without empty or None values"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Remove empty values from the dictionary"""
    res = {k: v for k, v in data.dictionary.items() if v is not None and v != ""}
    return OutputDataSchema(dictionary=res)
