import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_email_body_extract():
    input_data = InputDataSchema(
        email_body="Hello, please review the document. Thank you!", should_use_llm=False
    )
    result = await main_func(input_data)
    assert result.clean_email_body == "Hello, please review the document. Thank you!"
