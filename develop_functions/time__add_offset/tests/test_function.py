from datetime import timedelta

import pytest
from dateutil import parser
from dateutil.tz import tz
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_time__add_offset():
    # Тест 1: смещение на 1 день
    input_1 = InputDataSchema(
        datetime="2025-01-13T14:30:00", timezone="UTC", offset="1d"
    )
    result_1 = await main_func(input_1)
    expected_1 = parser.parse("2025-01-13T14:30:00").astimezone(tz=None) + timedelta(
        days=1
    )
    assert parser.parse(result_1.datetime).replace(tzinfo=None) == expected_1.replace(
        tzinfo=None
    )

    # Тест 2: смещение на 2 часа 30 минут
    input_2 = InputDataSchema(
        datetime="2099-01-13T14:30:00", timezone="UTC", offset="2h 30m"
    )
    result_2 = await main_func(input_2)
    expected_2 = parser.parse("2099-01-13T14:30:00").astimezone(tz=None) + timedelta(
        hours=2, minutes=30
    )
    assert parser.parse(result_2.datetime).replace(tzinfo=None) == expected_2.replace(
        tzinfo=None
    )

    # Тест 3: смещение на 1 день, 5 часов, 10 минут и 3 секунды
    input_3 = InputDataSchema(
        datetime="2024-10-31T01:30:00-05:00", timezone="UTC", offset="1d 5h 10m 3s"
    )
    result_3 = await main_func(input_3)
    expected_3 = parser.parse("2024-10-31T01:30:00-05:00").astimezone(
        tz.gettz("UTC")
    ) + timedelta(days=1, hours=5, minutes=10, seconds=3)
    assert parser.parse(result_3.datetime) == expected_3

    # Тест 4: только 45 секунд смещения
    input_4 = InputDataSchema(
        datetime="2024-12-31T23:59:30", timezone="UTC", offset="45s"
    )
    result_4 = await main_func(input_4)
    expected_4 = parser.parse("2024-12-31T23:59:30").astimezone(tz=None) + timedelta(
        seconds=45
    )
    assert parser.parse(result_4.datetime).replace(tzinfo=None) == expected_4.replace(
        tzinfo=None
    )
