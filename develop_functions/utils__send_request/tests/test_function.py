import pytest
from tests import TEST_CASES
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_function():
    for test_case in TEST_CASES:
        res = await main_func(InputDataSchema(**test_case.args_data))
        for k, v in test_case.returns_data.items():
            assert res.model_dump()[k] == v
