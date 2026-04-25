from datetime import datetime

from dateutil import parser, tz
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    datetime: str = Field(
        ...,
        description="""
        datetime in any format you want:
        - iso: 2000-10-31T01:30:00.000-05:00
        - Human like: 13 Jan, 2025, 14:30
        """,
    )
    timezone: str | None = Field(
        None,
        description="Timezone to use for the date computation and comparison. Ex: 'UTC'",
    )


class OutputDataSchema(BaseModel):
    has_happened: bool = Field(
        ..., description="True if the datetime has happened, False otherwise"
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """
    Check if time has happened (in past)
    """
    tzinfo = tz.gettz(data.timezone) if data.timezone else tz.UTC
    dt = parser.parse(data.datetime)

    # If dt is naive, make it aware using tzinfo
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tzinfo)
    else:
        # Convert to the target timezone
        dt = dt.astimezone(tzinfo)

    now = datetime.now(tzinfo)

    return OutputDataSchema(has_happened=dt < now)
