import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_tokens_calculate():
    input_data = InputDataSchema(text="Hello, how are you?")
    result = main_func(input_data)
    assert result.token_num == 6
