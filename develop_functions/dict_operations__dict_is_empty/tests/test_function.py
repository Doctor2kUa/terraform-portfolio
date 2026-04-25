import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__dict_is_empty():
    input_data = InputDataSchema(dictionary={})
    expected_output = True
    result = await main_func(input_data)
    assert result.result == expected_output
