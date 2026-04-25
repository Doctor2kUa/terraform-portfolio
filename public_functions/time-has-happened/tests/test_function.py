import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_main_func():
    result_1 = await main_func(InputDataSchema(datetime="13 Jan, 2025, 14:30"))
    result_2 = await main_func(InputDataSchema(datetime="13 Jan, 2099, 14:30"))
    result_3 = await main_func(
        InputDataSchema(datetime="2024-10-31T01:30:00.000-05:00")
    )
    result_4 = await main_func(
        InputDataSchema(datetime="2099-10-31T01:30:00.000-05:00")
    )
    assert result_1.has_happened is True
    assert result_2.has_happened is False
    assert result_3.has_happened is True
    assert result_4.has_happened is False
