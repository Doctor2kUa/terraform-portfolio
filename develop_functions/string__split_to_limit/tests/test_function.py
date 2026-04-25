import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_string_split_to_limit():
    input_data = InputDataSchema(
        string="The quick brown fox jumps over the lazy dog", limit=10
    )
    result = main_func(input_data)
    assert result.response == [
        "The quick",
        "brown fox",
        "jumps",
        "over the",
        "lazy dog",
    ]
