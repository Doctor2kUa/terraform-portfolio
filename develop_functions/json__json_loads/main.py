import json
import re
from contextlib import suppress
from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    text: str = Field(..., description="The text from which to extract JSON")
    default: Any | None = Field(
        None, description="The default value to return if extraction fails"
    )


class OutputDataSchema(BaseModel):
    loaded_data: Any | None = Field(..., description="The extracted JSON")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Extract JSON from text"""
    text = re.sub(r"```json|```python|```|“|”", "", data.text)
    try:
        res = json.loads(text)
    except Exception:
        res = data.default
        with suppress(Exception):
            res = eval(text)
            if not isinstance(res, (dict, list)):
                res = data.default

    return OutputDataSchema(loaded_data=res)
