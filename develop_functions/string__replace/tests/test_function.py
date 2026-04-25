import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_string_replace():
    input_data = InputDataSchema(
        string="Hello World", old_value="World", new_value="Python"
    )
    result = main_func(input_data)
    assert result.string_replaced == "Hello Python"
