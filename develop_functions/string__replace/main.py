from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    string: str = Field(
        ..., description="String in which to replace old values with new ones."
    )
    old_value: str = Field(..., description="Value to be replaced in the string.")
    new_value: str = Field(..., description="Value to replace the old value with.")


class OutputDataSchema(BaseModel):
    string_replaced: str = Field(
        ..., description="String after replacing old values with new ones."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Replace old value with new value in the string"""
    string = data.string
    old_value = data.old_value
    new_value = data.new_value
    res = string.replace(old_value, new_value)
    return OutputDataSchema(string_replaced=res)
