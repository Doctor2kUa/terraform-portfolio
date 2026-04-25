import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_generate_uuid():
    # Test with separator
    input_data = InputDataSchema(separator="_", numbers_amount=None)
    result = main_func(input_data)
    assert "_" in result.generated_uuid

    # Test with numbers only
    input_data = InputDataSchema(numbers_amount=5)
    result = main_func(input_data)
    assert len(result.generated_uuid) == 5
    assert result.generated_uuid.isdigit()
