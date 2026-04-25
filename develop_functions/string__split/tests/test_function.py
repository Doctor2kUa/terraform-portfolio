import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_string_split():
    input_data = InputDataSchema(string="apple,banana,cherry", separator=",")
    result = main_func(input_data)
    assert result.string_split == ["apple", "banana", "cherry"]
