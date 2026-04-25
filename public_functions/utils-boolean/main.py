from typing import Any, Literal

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    value: Any = Field(..., description="Value or expression")
    value_type: Literal["expression", "value"] = Field(
        "value", description="Type of the value"
    )


class OutputDataSchema(BaseModel):
    result: Any = Field(..., description="The result of the operation")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Checks the expression or value or returns True or False"""
    match data.value_type:
        case "expression":
            return OutputDataSchema(result=eval(data.value))
        case "value":
            return OutputDataSchema(result=bool(data.value))
        case _:
            raise ValueError(f"Unknown value_type: {data.value_type}")
