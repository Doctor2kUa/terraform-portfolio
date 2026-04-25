from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    string: str = Field(..., description="String to convert.")


class OutputDataSchema(BaseModel):
    string_formatted: str = Field(..., description="String after conversion.")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """String to convert to lowercase."""
    string = data.string
    res = string.lower()
    return OutputDataSchema(string_formatted=res)
