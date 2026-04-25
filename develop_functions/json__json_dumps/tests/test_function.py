import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_json_operations__json_dumps():
    data = InputDataSchema(obj={"key": "value"}, indent=4)
    result = await main_func(data)
    assert result.json_str == '{\n    "key": "value"\n}'
