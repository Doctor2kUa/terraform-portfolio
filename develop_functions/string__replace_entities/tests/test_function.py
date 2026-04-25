import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_string_replace_entities():

    input_data = InputDataSchema(
        string="Contact me at example@example.com",
        entity="email",
        replace_with="[EMAIL]",
    )
    result = main_func(input_data)
    assert result.string_replaced == "Contact me at [EMAIL]"

    input_data = InputDataSchema(
        string="Visit my website at http://example.com",
        entity="url",
        replace_with="[URL]",
    )
    result = main_func(input_data)
    assert result.string_replaced == "Visit my website at [URL]"

    input_data = InputDataSchema(
        string="My phone number is 123-456-7890",
        entity="number",
        replace_with="[NUMBER]",
    )
    result = main_func(input_data)
    assert result.string_replaced == "My phone number is [NUMBER]-[NUMBER]-[NUMBER]"
