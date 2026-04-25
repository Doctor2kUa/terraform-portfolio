import pytest
from main import InputDataSchema, convert_time_str_to_seconds, main_func


@pytest.mark.asyncio
async def test_main_func():
    input_data = InputDataSchema(time_period=1)
    result = await main_func(input_data)
    assert result.seconds == 1


@pytest.mark.asyncio
async def test_time_conversion():
    input_data = "2d 1m 3s"
    result = convert_time_str_to_seconds(input_data)
    assert result == 172863
