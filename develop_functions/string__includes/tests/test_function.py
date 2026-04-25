import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_string_includes():
    input_data = InputDataSchema(string="Hello, World!", substring="World")
    result = main_func(input_data)
    assert result.result is True

    input_data = InputDataSchema(string="Hello, World!", substring="Python")
    result = main_func(input_data)
    assert result.result is False
