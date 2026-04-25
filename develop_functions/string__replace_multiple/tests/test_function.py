import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_string_replace_multiple():
    input_data = InputDataSchema(
        string="Hello name, you are age years old",
        dictionary={"name": "John", "age": "30"},
    )
    result = main_func(input_data)
    assert result.string_replaced == "Hello John, you are 30 years old"
