import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__dict_get_items_if_value_contains_key():
    input_data = InputDataSchema(
        dictionary={"a": {"inner_key": 1}, "b": 2}, key="inner_key"
    )
    expected_output = {"a": {"inner_key": 1}}
    result = await main_func(input_data)
    assert result.dictionary == expected_output
