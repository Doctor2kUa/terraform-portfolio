import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__dict_remove_empty_values():
    input_data = InputDataSchema(dictionary={"a": 1, "b": "", "c": None})
    expected_output = {"a": 1}
    result = await main_func(input_data)
    assert result.dictionary == expected_output
