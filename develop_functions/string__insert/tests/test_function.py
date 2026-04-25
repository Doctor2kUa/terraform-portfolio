import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_string_insert():
    input_data = InputDataSchema(
        string="Hello, {name}!", dict_of_values={"name": "John"}
    )
    result = main_func(input_data)
    assert result.string_formatted == "Hello, John!"
