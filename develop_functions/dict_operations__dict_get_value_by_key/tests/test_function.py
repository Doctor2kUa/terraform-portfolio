import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__dict_get_key_by_value():
    input_data = InputDataSchema(dictionary={"a": 1}, key="a", default_value=None)
    expected_output = 1
    result = await main_func(input_data)
    assert result.value == expected_output
