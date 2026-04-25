from typing import Any

from pydantic import BaseModel, Field
from utils import get_elements


class InputDataSchema(BaseModel):
    lst_obj: list[Any] | None = Field(None, description="List object")
    element: Any = Field(..., description="Element to check in the list")


class OutputDataSchema(BaseModel):
    result: bool = Field(
        ..., description="True if the element is in list; otherwise False"
    )


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Returns True if element is in list or False if not"""
    lst_obj = data.lst_obj
    element = data.element
    elements_list = get_elements(lst_obj, element)
    res = bool(elements_list)
    if not res:
        res = element in lst_obj
    return OutputDataSchema(result=res)
