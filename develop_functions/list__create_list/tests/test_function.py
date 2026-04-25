import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_list__create_list():
    data = InputDataSchema(elements="a,b,c")
    response = await main_func(data)
    assert response.list_obj == ["a", "b", "c"]
