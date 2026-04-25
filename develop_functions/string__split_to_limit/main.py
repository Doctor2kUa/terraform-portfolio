from pydantic import BaseModel, Field
from utils import split_string_up_to_limit


class InputDataSchema(BaseModel):
    string: str = Field(..., description="String to split into chunks within a limit.")
    limit: int = Field(
        ..., description="Limit indicating the maximum length of each chunk."
    )


class OutputDataSchema(BaseModel):
    response: list = Field(
        ..., description="List of string chunks after splitting within limit."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Split string up to limit"""
    string = data.string
    limit = data.limit
    res = split_string_up_to_limit(string, limit)
    return OutputDataSchema(response=res)
