import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_json_operations__json_loads():
    data = InputDataSchema(text='{"key": "value"}')
    result = await main_func(data)
    assert result.loaded_data == {"key": "value"}


@pytest.mark.asyncio
async def test_json_operations__json_loads_fails():
    default_value = "No val"
    data = InputDataSchema(text='"key": "value"}', default=default_value)
    result = await main_func(data)
    assert result.loaded_data == default_value
