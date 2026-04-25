import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_list__is_element_in_list():
    data = InputDataSchema(lst_obj=["a", "b", "c"], element="b")
    response = await main_func(data)
    assert response.result is True
