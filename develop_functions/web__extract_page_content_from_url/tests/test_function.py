import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_main_func():
    input_data = InputDataSchema(page_url="http://example.com", should_clear_html=True)
    result = await main_func(input_data)
    assert isinstance(result.page_content, str)
