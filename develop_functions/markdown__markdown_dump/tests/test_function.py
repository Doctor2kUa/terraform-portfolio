import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_markdown_operations__markdown_dump():
    data = InputDataSchema(obj={"key": "value"})
    result = await main_func(data)
    assert result.md_string == "* **key:** value"
