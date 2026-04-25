import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_main_func():
    input_data = InputDataSchema(
        value_1=True,
        value_3="asd",
    )
    result = await main_func(input_data)
    assert result.result_1 is True
    assert result.result_3 == "asd"
