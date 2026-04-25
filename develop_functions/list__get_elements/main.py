from typing import Any

from pydantic import BaseModel, Field
from utils import QUERY_EXAMPLE_DESCRIPTION, get_elements


class InputDataSchema(BaseModel):
    lst_obj: list[Any] | None = Field(None, description="List object")
    query: dict | None = Field(
        None,
        description=f"Query to get matching elements.\n{QUERY_EXAMPLE_DESCRIPTION}",
    )
    select_fields: list[str] | None = Field(
        None,
        description="List of fields for dictionaries inside to select. If None - returns all fields",
    )
    should_return_first: bool = Field(
        False, description="If True - returns only first element"
    )


class OutputDataSchema(BaseModel):
    elements: list[Any] | Any = Field(
        ..., description="Elements or 1 element from the list that match the query"
    )


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Retrieves elements from the list a list. If you pass query - counts only elements that match query."""
    query = data.query
    lst = data.lst_obj or []
    res = get_elements(lst, query) if query is not None else lst
    if data.select_fields is not None and all(isinstance(item, dict) for item in res):
        res = [
            {k: v for k, v in item.items() if k in data.select_fields} for item in res
        ]
    if data.should_return_first:
        res = res[0] if bool(res) else None
    return OutputDataSchema(elements=res)
