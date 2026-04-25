import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_get_random_username():
    input_data = InputDataSchema(words_num=4)
    result = main_func(input_data)
    assert len(result.random_username.split("-")) == 4
