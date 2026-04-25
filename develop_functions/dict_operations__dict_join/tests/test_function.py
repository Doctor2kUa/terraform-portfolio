import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__dict_join():
    input_data = InputDataSchema(
        dictionary_1={"a": 1}, dictionary_2={"b": 2}, join_type="left"
    )
    expected_output = {"a": 1}
    result = await main_func(input_data)
    assert result.dictionary == expected_output
