from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    value_1: Any = Field(description="Value to be echoed")
    value_2: Any | None = Field(None, description="Value to be echoed")
    value_3: Any | None = Field(None, description="Value to be echoed")


class OutputDataSchema(BaseModel):
    result_1: Any = Field(description="The result of the operation")
    result_2: Any | None = Field(None, description="The result of the operation")
    result_3: Any | None = Field(None, description="The result of the operation")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Echo function. Accepts and returns the same value"""
    return OutputDataSchema(
        result_1=data.value_1,
        result_2=data.value_2,
        result_3=data.value_3,
    )
