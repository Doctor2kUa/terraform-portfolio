from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    string: str = Field(..., description="String to strip whitespace and quotes from.")


class OutputDataSchema(BaseModel):
    string_stripped: str = Field(
        ..., description="String after stripping whitespace and quotes."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Strip whitespace from the string"""
    string = data.string
    res = string.strip()
    return OutputDataSchema(string_stripped=res)
