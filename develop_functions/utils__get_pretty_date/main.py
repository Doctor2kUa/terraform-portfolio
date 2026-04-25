from datetime import datetime, timedelta
from typing import Literal
from zoneinfo import ZoneInfo

from consts import (
    PRETTY_DATE_FORMAT,
    PRETTY_DATE_TIME_FORMAT,
    STANDARD_DATE_FORMAT,
    STANDARD_DATE_TIME_FORMAT,
)
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    only_date: bool = Field(
        False, description="Flag to determine if only the date should be returned."
    )
    delta: int = Field(
        0,
        description="Time delta in minutes, positive or negative, to adjust current time.",
    )
    formating: Literal["standard", "pretty", "timestamp"] = Field(
        "pretty", description="Format type for the date string or timestamp."
    )
    timezone: str = Field(
        "UTC", description="Timezone to use for the date computation."
    )


class OutputDataSchema(BaseModel):
    formatted_date: str | float = Field(
        ..., description="Formatted date string or timestamp."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Get pretty date"""
    only_date = data.only_date
    delta = data.delta
    formating = data.formating
    timezone = data.timezone

    if formating == "timestamp":
        res = datetime.now(tz=ZoneInfo(timezone)).timestamp()
    else:
        date_format = (
            PRETTY_DATE_FORMAT if formating == "pretty" else STANDARD_DATE_FORMAT
        )
        date_time_format = (
            PRETTY_DATE_TIME_FORMAT
            if formating == "pretty"
            else STANDARD_DATE_TIME_FORMAT
        )
        res = (
            (datetime.now(tz=ZoneInfo(timezone)) + timedelta(minutes=delta)).strftime(  # type: ignore[assignment]
                date_format,
            )
            if only_date
            else (
                datetime.now(tz=ZoneInfo(timezone)) + timedelta(minutes=delta)
            ).strftime(
                date_time_format,
            )
        )
    return OutputDataSchema(formatted_date=res)
