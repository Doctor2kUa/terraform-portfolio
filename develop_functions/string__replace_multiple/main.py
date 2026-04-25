import re

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    string: str = Field(..., description="String in which to replace multiple values.")
    dictionary: dict = Field(
        ...,
        description="Dictionary where keys are old values to be replaced and values are new values to replace with.",
    )


class OutputDataSchema(BaseModel):
    string_replaced: str = Field(
        ..., description="String after replacing multiple values."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Replace multiple strings in a string"""
    string = data.string
    dictionary = data.dictionary

    dictionary_escaped = dict((re.escape(k), v) for k, v in dictionary.items())
    pattern = re.compile("|".join(dictionary_escaped.keys()))
    res = pattern.sub(lambda m: dictionary_escaped[re.escape(m.group(0))], string)
    return OutputDataSchema(string_replaced=res)
