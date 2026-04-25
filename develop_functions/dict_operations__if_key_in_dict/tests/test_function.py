import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__if_key_in_dict():
    input_data = InputDataSchema(dictionary={"a": 1}, key="a")
    expected_output = True
    result = await main_func(input_data)
    assert result.result == expected_output
