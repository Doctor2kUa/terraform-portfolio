from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    pass


class OutputDataSchema(BaseModel):
    pass


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Switch function. has no I/O and - intended only for conditions"""
    return OutputDataSchema()
