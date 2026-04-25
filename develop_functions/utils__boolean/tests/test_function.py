import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_main_func():
    input_data = InputDataSchema(value=10)
    result = await main_func(input_data)
    assert result.result is True
