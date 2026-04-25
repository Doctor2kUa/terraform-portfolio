import re
from typing import Literal

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    string: str = Field(..., description="String from which to replace entities.")
    entity: Literal["url", "email", "number"] = Field(
        ..., description="Type of entity to replace."
    )
    replace_with: str = Field("", description="String to replace the entity with.")


class OutputDataSchema(BaseModel):
    string_replaced: str = Field(
        ...,
        description="String after replacing entities with the specified replacement.",
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Replace entities in the string"""
    string = data.string
    entity = data.entity
    replace_with = data.replace_with

    match entity:
        case "url":
            pattern = re.compile(
                r"(?:https?://)?(?:www\.)?[a-zA-Z0-9.-]+\.[a-zA-Z]{2,6}(?:/[^\s]*)?",
            )
        case "email":
            pattern = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
        case "number":
            pattern = re.compile(r"\b\d+(?:\.\d+)?\b")
        case _:
            raise ValueError(f"Invalid entity: {entity}")
    res = re.sub(pattern, replace_with, string).strip()
    return OutputDataSchema(string_replaced=res)
