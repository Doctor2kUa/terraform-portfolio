from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    string: str = Field(
        ...,
        description="String with placeholders to insert values into. Ex: Hello, {first_name} {last_name}!",
    )
    dict_of_values: dict = Field(
        ...,
        description="Dictionary with keys matching placeholders in the string and corresponding values to insert.",
    )


class OutputDataSchema(BaseModel):
    string_formatted: str = Field(
        ..., description="String after values have been inserted."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Insert values from a dictionary into a string"""
    string = data.string
    dict_of_values = data.dict_of_values

    res = string.format(**dict_of_values)
    return OutputDataSchema(string_formatted=res)
