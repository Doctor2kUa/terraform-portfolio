import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__dict_get_or_set_key_value():
    input_data = InputDataSchema(dictionary={"a": 1}, key="b", value=2)
    expected_output = {"a": 1, "b": 2}
    result = await main_func(input_data)
    assert result.key_value == expected_output
