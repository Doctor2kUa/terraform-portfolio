import pytest
from main import FileDataSchema, InputDataSchema, main_func


@pytest.mark.asyncio
async def test_file_add_to_zip():
    input_data = InputDataSchema(
        files_base64=[
            FileDataSchema(file_base64="aGVsbG8=", file_name="hello.txt"),
        ]
    )
    result = await main_func(input_data)
    assert bool(result.archive) is not False
