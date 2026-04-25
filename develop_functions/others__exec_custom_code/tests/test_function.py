import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_exec_custom_code():
    test_code = """
async def sum(a, b):
    return a + b
return await sum(1, 2)
    """.strip()
    expected = 3

    output = await main_func(InputDataSchema(code_str=test_code))
    assert output.result == expected
