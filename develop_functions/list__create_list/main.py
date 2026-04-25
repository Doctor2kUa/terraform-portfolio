from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    elements: str | None = Field(
        None, description="String with elements split by comma"
    )


class OutputDataSchema(BaseModel):
    list_obj: list = Field(..., description="Created list")


async def main_func(
    data: InputDataSchema,  # noqa
) -> OutputDataSchema:
    """Creates list"""
    lst = data.elements.split(",") if data.elements is not None else []
    return OutputDataSchema(list_obj=lst)
