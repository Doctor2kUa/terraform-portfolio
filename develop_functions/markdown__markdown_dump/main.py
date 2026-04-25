from typing import Any

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    obj: Any = Field(..., description="The object to be formatted to Markdown")


class OutputDataSchema(BaseModel):
    md_string: str = Field(
        ..., description="The Markdown string of the formatted object"
    )


def _format(obj: Any, level: int = 0) -> list[str]:
    indent = " " * (level * 4)
    lines = []

    if len(obj) == 0:
        return []
    if isinstance(obj, list):
        for e in obj:
            new_lines = _format(e, level + 1)
            lines.append(f"{indent}* {new_lines[0]}")
            lines.extend(new_lines[1:])
        return lines
    if isinstance(obj, dict):
        for k, v in obj.items():
            new_lines_for_value = _format(v, level + 1)
            lines.append(f"{indent}* **{k!s}:** {new_lines_for_value[0]}")
            lines.extend(new_lines_for_value[1:])
        return lines
    else:
        return [str(obj)]


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Returns the object in Markdown format"""
    res = "\n".join(_format(data.obj))
    return OutputDataSchema(md_string=res)
