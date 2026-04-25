from datetime import datetime, timedelta

from dateutil import parser, tz
from pydantic import BaseModel, Field
from utils import convert_time_str_to_seconds


class InputDataSchema(BaseModel):
    datetime: str = Field(
        ...,
        description="""
        datetime in any format you want:
        - iso: 2000-10-31T01:30:00.000-05:00
        - Human like: 13 Jan, 2025, 14:30
        """,
    )
    timezone: str = Field(
        "UTC", description="Timezone to use for the date computation and comparison."
    )
    offset: str = Field(
        ...,
        description="""Offset in format "_d _h _m", ex: "1d 5h 10m 3s". ex: "3s" """,
    )


class OutputDataSchema(BaseModel):
    datetime: str = Field(
        ..., description="Datetime in ISO format, ex: 2000-10-31T01:30:00.000-05:00"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """
    Add an offset to a datetime
    """
    offset_seconds = convert_time_str_to_seconds(data.offset)
    dt = parser.parse(data.datetime) if data.datetime else datetime.now()
    tzinfo = tz.gettz(data.timezone) if data.timezone else None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tzinfo)
    else:
        dt = dt.astimezone(tzinfo)

    dt = dt + timedelta(seconds=offset_seconds)
    return OutputDataSchema(datetime=dt.isoformat())
