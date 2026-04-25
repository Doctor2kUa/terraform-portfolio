import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_dict_operations__dict_create():
    input_data = InputDataSchema(keys=["a", "b"], values=[1, 2])
    expected_output = {"a": 1, "b": 2}
    result = await main_func(input_data)
    assert result.dictionary == expected_output
