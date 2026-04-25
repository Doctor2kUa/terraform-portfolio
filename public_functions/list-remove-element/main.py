from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    lst_obj: list[Any] | None = Field(None, description="List object")
    element: Any = Field(..., description="Element to remove from the list")


class OutputDataSchema(BaseModel):
    lst_obj: list = Field(..., description="List with removed element")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Removes element to list"""
    lst = data.lst_obj or []
    if data.element in lst:
        lst.remove(data.element)
    return OutputDataSchema(lst_obj=lst)
