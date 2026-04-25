from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "only_date, delta, formating, timezone",
    [
        (False, 0, "pretty", "UTC"),
        (True, 60, "pretty", "UTC"),
        (False, -60, "standard", "Europe/Moscow"),
        (True, 0, "standard", "Europe/Moscow"),
        (False, 0, "timestamp", "UTC"),
    ],
)
async def test_utils_get_pretty_date(only_date, delta, formating, timezone):
    input_data = InputDataSchema(
        only_date=only_date,
        delta=delta,
        formating=formating,
        timezone=timezone,
    )

    result = main_func(input_data)
    now = datetime.now(tz=ZoneInfo(timezone)) + timedelta(minutes=delta)

    if formating == "timestamp":
        assert isinstance(result.formatted_date, float)
        assert abs(result.formatted_date - now.timestamp()) < 5  # +- 5 seconds
    else:
        if formating == "pretty":
            date_format = "%A, %B %d, %Y" if only_date else "%A, %B %d, %Y at %I:%M %p"
        else:
            date_format = "%d/%m/%y" if only_date else "%d/%m/%y %H:%M"

        expected = now.strftime(date_format)
        assert isinstance(result.formatted_date, str)
        assert result.formatted_date == expected


@pytest.mark.asyncio
async def test_invalid_timezone():
    input_data = InputDataSchema(formating="timestamp", timezone="Invalid/Timezone")

    with pytest.raises(Exception):
        main_func(input_data)
