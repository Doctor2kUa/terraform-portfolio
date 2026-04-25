from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    string: str = Field(..., description="String to split by a separator.")
    separator: str = Field(..., description="Separator to split the string by.")


class OutputDataSchema(BaseModel):
    string_split: list = Field(
        ...,
        description="List of substrings obtained after splitting the string by the separator.",
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Split a string by a separator"""
    string = data.string
    separator = data.separator
    res = string.split(separator)
    return OutputDataSchema(string_split=res)
