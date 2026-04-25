import json
from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    obj: Any = Field(..., description="The object to be JSON serialized")
    indent: int | None = Field(
        None, description="The number of spaces to use as an indentation"
    )


class OutputDataSchema(BaseModel):
    json_str: str = Field(..., description="The JSON string of the serialized object")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Convert dict or list[dict] to JSON string"""
    res = json.dumps(data.obj, ensure_ascii=False, indent=data.indent)
    return OutputDataSchema(json_str=res)
