import pytest
from main import InputDataSchema, main_func

files_data = [
    InputDataSchema(content="Hello World", file_name="test.pdf", text_type="plain"),
    InputDataSchema(
        content=[{"col1": "Hello World"}], file_name="test.xlsx", text_type="plain"
    ),
    InputDataSchema(content="Hello World", file_name="test.docx", text_type="plain"),
    InputDataSchema(content="Hello World", file_name="test.doc", text_type="plain"),
    InputDataSchema(content="Hello World", file_name="test.txt", text_type="plain"),
    # ---
    InputDataSchema(content="Hello World", file_name="test.pdf", text_type="html"),
    InputDataSchema(content="Hello World", file_name="test.docx", text_type="html"),
]


@pytest.mark.asyncio
@pytest.mark.parametrize("input_data", files_data)
async def test_text_to_file(input_data):
    print(
        f"Running test for text to file: {input_data.file_name} {input_data.text_type}"
    )
    result = await main_func(input_data)
    assert bool(result.file_base64) is not False
