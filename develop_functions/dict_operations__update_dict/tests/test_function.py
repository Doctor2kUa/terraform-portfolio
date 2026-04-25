import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__update_dict():
    input_data = InputDataSchema(dictionary_1={"a": 1}, dictionary_2={"b": 2})
    expected_output = {"a": 1, "b": 2}
    result = await main_func(input_data)
    assert result.dictionary == expected_output
