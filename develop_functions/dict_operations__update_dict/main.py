from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary_1: dict = Field(..., description="First dictionary")
    dictionary_2: dict = Field(
        ..., description="Second dictionary to update first with"
    )


class OutputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(..., description="Updated dictionary")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Update the first dictionary with the second dictionary"""
    dictionary_1_copy = data.dictionary_1
    dictionary_1_copy.update(data.dictionary_2)
    return OutputDataSchema(dictionary=dictionary_1_copy)
