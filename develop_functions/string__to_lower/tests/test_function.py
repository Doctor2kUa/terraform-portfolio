import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_string_to_lower():
    input_data = InputDataSchema(string="HELLO WORLD")
    result = main_func(input_data)
    assert result.string_formatted == "hello world"
