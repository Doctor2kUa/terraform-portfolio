import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_list__add_element():
    data = InputDataSchema(lst_obj=["a", "b", "c"], list_to_add=["d"])
    response = await main_func(data)
    assert response.lst_obj == ["a", "b", "c", "d"]
