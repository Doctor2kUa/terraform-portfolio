import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__dict_get_items_with_values():
    input_data = InputDataSchema(dictionary={"a": 1, "b": 2, "c": 3}, values=[1, 3])
    expected_output = {"a": 1, "c": 3}
    result = await main_func(input_data)
    assert result.dictionary == expected_output
