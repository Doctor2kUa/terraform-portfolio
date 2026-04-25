from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    string: str = Field(
        ..., description="String to check for the presence of a substring."
    )
    substring: str = Field(..., description="Substring to check for within the string.")


class OutputDataSchema(BaseModel):
    result: bool = Field(
        ..., description="Boolean indicating if substring is present in string."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Check if a substring is present in a string"""
    string = data.string
    substring = data.substring
    res = substring in string
    return OutputDataSchema(result=res)
