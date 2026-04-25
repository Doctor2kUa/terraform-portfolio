from typing import Any

from pydantic import BaseModel, Field
from utils import QUERY_EXAMPLE_DESCRIPTION, get_elements


class InputDataSchema(BaseModel):
    lst_obj: list[Any] | None = Field(None, description="List object")
    query: dict | None = Field(
        None,
        description=f"Query to count matching elements.\n{QUERY_EXAMPLE_DESCRIPTION}",
    )


class OutputDataSchema(BaseModel):
    count: int = Field(..., description="Count of elements matching the query")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Counts the number of elements in a list. If you pass query - counts only elements that match query."""
    query = data.query
    lst = data.lst_obj or []
    res = len(lst) if query is None else len(get_elements(lst, query))
    return OutputDataSchema(count=res)
