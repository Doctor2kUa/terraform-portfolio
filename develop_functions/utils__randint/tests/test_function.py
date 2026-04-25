import pytest
from main import InputDataSchema, main_func


@pytest.mark.asyncio
async def test_generate_uuid():
    # Test with numbers only
    input_data = InputDataSchema(from_number=1, to_number=10)
    result = main_func(input_data)
    assert isinstance(result.random_number, int)
