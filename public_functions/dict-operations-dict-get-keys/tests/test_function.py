import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__dict_get_keys():
    input_data = InputDataSchema(dictionary={"a": 1, "b": 2})
    expected_output = ["a", "b"]
    result = await main_func(input_data)
    assert result.keys == expected_output
