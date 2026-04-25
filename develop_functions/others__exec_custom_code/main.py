from typing import Any

from executor import ActionExecutor
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    code_str: str = Field(
        ...,
        description="""
Code string to execute. Provided code will be executed in async, so write it like you'd write in Python code.
Example: 
```
async def sum(a, b):
    return a + b
# other code ...
return await sum(1, 2)
```
        """,
    )


class OutputDataSchema(BaseModel):
    result: Any = Field(..., description="Result of your code")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Execute arbitrary code."""
    executor = ActionExecutor()
    result = await executor.arun(data.code_str)
    return OutputDataSchema(result=result)
