from typing import Any

from pydantic import BaseModel, Field

NOT_GIVEN = "__NOT_GIVEN__"


class InputDataSchema(BaseModel):
    string: str = Field(
        ...,
        description="String with placeholders to insert values into. Ex: Hello, {first_name} {last_name}!",
    )
    key_1: str = Field(NOT_GIVEN, description="Key to be replaced in the string.")
    value_1: Any = Field(NOT_GIVEN, description="Value to replace the key with.")
    key_2: str = Field(NOT_GIVEN, description="Key to be replaced in the string.")
    value_2: Any = Field(NOT_GIVEN, description="Value to replace the key with.")
    key_3: str = Field(NOT_GIVEN, description="Key to be replaced in the string.")
    value_3: Any = Field(NOT_GIVEN, description="Value to replace the key with.")
    key_4: str = Field(NOT_GIVEN, description="Key to be replaced in the string.")
    value_4: Any = Field(NOT_GIVEN, description="Value to replace the key with.")
    key_5: str = Field(NOT_GIVEN, description="Key to be replaced in the string.")
    value_5: Any = Field(NOT_GIVEN, description="Value to replace the key with.")


class OutputDataSchema(BaseModel):
    string_formatted: str = Field(
        ..., description="String after values have been inserted."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Insert keys and values into a string"""
    string = data.string
    dict_of_values = {
        data.key_1: data.value_1,
        data.key_2: data.value_2,
        data.key_3: data.value_3,
        data.key_4: data.value_4,
        data.key_5: data.value_5,
    }
    dict_of_values = {k: v for k, v in dict_of_values.items() if v != NOT_GIVEN}

    res = string.format(**dict_of_values)
    return OutputDataSchema(string_formatted=res)
