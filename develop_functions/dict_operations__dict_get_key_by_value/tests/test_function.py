import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__dict_get_key_by_value():
    input_data = InputDataSchema(dictionary={"a": 1}, value=1, default_value=None)
    expected_output = "a"
    result = await main_func(input_data)
    assert result.key == expected_output
