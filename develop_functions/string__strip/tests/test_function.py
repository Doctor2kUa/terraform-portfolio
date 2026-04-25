import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_string_strip():

    input_data = InputDataSchema(string="  Hello World! ")
    result = main_func(input_data)
    assert result.string_stripped == "Hello World!"
