from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    lst_obj: list[Any] | None = Field(None, description="List object")
    list_to_add: list[Any] = Field(
        ...,
        description="List object to add to the list (extend, put all elements at the end)",
    )


class OutputDataSchema(BaseModel):
    lst_obj: list = Field(..., description="List with removed element")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Puts elements from one list to another list"""
    lst = data.lst_obj or []
    lst.extend(data.list_to_add)
    return OutputDataSchema(lst_obj=lst)
