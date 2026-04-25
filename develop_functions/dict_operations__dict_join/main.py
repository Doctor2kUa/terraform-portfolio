from typing import Any, Literal

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    dictionary_1: dict = Field(..., description="First dictionary")
    dictionary_2: dict = Field(..., description="Second dictionary to join with first")
    join_type: Literal["inner", "left", "right", "outer"] = Field(
        "inner", description="Type of join to perform"
    )


class OutputDataSchema(BaseModel):
    dictionary: dict[Any, Any] = Field(..., description="Joined dictionary")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Join two dictionaries based on the join type"""
    keys_1 = set(data.dictionary_1.keys())
    keys_2 = set(data.dictionary_2.keys())

    if data.join_type == "inner":
        joined_keys = keys_1 & keys_2
    elif data.join_type == "left":
        joined_keys = keys_1
    elif data.join_type == "right":
        joined_keys = keys_2
    elif data.join_type == "outer":
        joined_keys = keys_1 ^ keys_2
    else:
        raise ValueError(
            f"Invalid join type: {data.join_type}. Must be 'inner', 'left', 'right', or 'outer'.",
        )

    result = {}
    for key in joined_keys:
        if key in keys_1:
            result[key] = data.dictionary_1[key]  # Include value from dictionary_1
        if data.join_type in ("inner", "right", "outer") and key in keys_2:
            # Include value from dictionary_2 only if required
            if isinstance(result.get(key), dict):
                result[key].update(data.dictionary_2[key])
            else:
                result[key] = data.dictionary_2[key]

    return OutputDataSchema(dictionary=result)
