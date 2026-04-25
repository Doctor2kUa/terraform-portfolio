from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    value_1: Any = Field(description="Value to be set")
    value_2: Any | None = Field(None, description="Value to be set")
    value_3: Any | None = Field(None, description="Value to be set")


class OutputDataSchema(BaseModel):
    result_1: Any = Field(description="The result of the operation")
    result_2: Any | None = Field(None, description="The result of the operation")
    result_3: Any | None = Field(None, description="The result of the operation")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Set data function. set specific vlue to the output data (works like echo)"""
    return OutputDataSchema(
        result_1=data.value_1,
        result_2=data.value_2,
        result_3=data.value_3,
    )
