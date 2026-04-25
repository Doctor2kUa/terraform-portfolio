import pytest
from main import InputDataSchema, main_func
from tests import TEST_CASES


@pytest.mark.asyncio
async def test_addition():
    assert 1 + 1 == 2


@pytest.mark.asyncio
async def test_function():
    for test_case in TEST_CASES:
        res = await main_func(InputDataSchema(**test_case.args_data))
        assert res.model_dump() == test_case.returns_data
