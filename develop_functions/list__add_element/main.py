from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    lst_obj: list[Any] | None = Field(None, description="List object")
    element: Any = Field(..., description="Element to add to the list")
    should_replace_if_exists: bool = Field(
        False,
        description="If True - replaces the element if it already exists. If False - appends the element",
    )


class OutputDataSchema(BaseModel):
    lst_obj: list = Field(..., description="List with added element")
    was_element_present: bool = Field(
        ...,
        description="True if the element was present in the list before adding; otherwise False",
    )


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Adds element to list"""
    lst = data.lst_obj or []
    el = data.element
    was_element_present = False
    if data.should_replace_if_exists and el in lst:
        was_element_present = True
        lst.remove(el)
    lst.append(data.element)
    return OutputDataSchema(lst_obj=lst, was_element_present=was_element_present)
