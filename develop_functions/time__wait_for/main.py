import asyncio

from pydantic import BaseModel, Field
from utils import convert_time_str_to_seconds


class InputDataSchema(BaseModel):
    time_period: float | str = Field(
        ...,
        description="""
        Number of seconds to wait.
        Also you can pass in format "_d _h _m", ex: "1d 5h 10m 3s".
        """,
    )


class OutputDataSchema(BaseModel):
    seconds: float = Field(..., description="number of seconds of sleep")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """
    Sleep for specified number of seconds
    """
    seconds_to_wait = data.time_period
    if isinstance(data.time_period, str):
        seconds_to_wait = convert_time_str_to_seconds(data.time_period)
    await asyncio.sleep(seconds_to_wait)
    return OutputDataSchema(seconds=seconds_to_wait)
