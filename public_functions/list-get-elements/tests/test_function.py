import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_list__get_elements():
    data = InputDataSchema(lst_obj=["a", "b", "c"], query=None)
    response = await main_func(data)
    assert len(response.elements) == 3


@pytest.mark.asyncio
async def test_list__get_elements_with_query():
    lst_obj = [
        {"name": "John", "age": 30, "animal": {"name": "Tyson", "type": "cat"}},
        {"name": "Jane", "age": 25, "animal": {"name": "Max", "type": "dog"}},
        {"name": "Bob", "age": 40, "animal": {"name": "Charlie", "type": "cat"}},
    ]
    query = {"name": "John", "animal.name": "Tyson"}
    data = InputDataSchema(lst_obj=lst_obj, query=query)
    response = await main_func(data)
    assert len(response.elements) == 1
