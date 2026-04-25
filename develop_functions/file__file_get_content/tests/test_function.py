import base64
import pathlib

import pytest
from main import InputDataSchema, main_func


@pytest.fixture
def sample_pdf():
    return pathlib.Path(__file__).parent / "data" / "sample.pdf"


@pytest.fixture
def sample_docx():
    return pathlib.Path(__file__).parent / "data" / "sample.docx"


@pytest.fixture
def sample_doc():
    return pathlib.Path(__file__).parent / "data" / "sample.doc"


@pytest.fixture
def sample_md():
    return pathlib.Path(__file__).parent / "data" / "sample.md"


@pytest.fixture
def sample_txt():
    return pathlib.Path(__file__).parent / "data" / "sample.txt"


@pytest.mark.asyncio
async def test_conversion_pdf(sample_pdf):
    input_data = InputDataSchema(
        file_name=sample_pdf.name,
        file_base64=base64.b64encode(sample_pdf.read_bytes()).decode("utf-8"),
    )
    result = await main_func(input_data)
    assert result.text.strip().lower() == "hello world!"


@pytest.mark.asyncio
async def test_conversion_docx(sample_docx):
    input_data = InputDataSchema(
        file_name=sample_docx.name,
        file_base64=base64.b64encode(sample_docx.read_bytes()).decode("utf-8"),
    )
    result = await main_func(input_data)
    assert result.text.strip().lower() == "hello world!"


# @pytest.mark.asyncio
# async def test_conversion_doc(sample_doc):
#     input_data = InputDataSchema(
#         file_name=sample_doc.name,
#         file_base64=base64.b64encode(sample_doc.read_bytes()).decode("utf-8"),
#     )
#     result = await main_func(input_data)
#     assert result.text.strip().lower() == "hello world!"


@pytest.mark.asyncio
async def test_conversion_md(sample_md):
    input_data = InputDataSchema(
        file_name=sample_md.name,
        file_base64=base64.b64encode(sample_md.read_bytes()).decode("utf-8"),
    )
    result = await main_func(input_data)
    assert result.text.strip().lower() == "hello world!"


@pytest.mark.asyncio
async def test_conversion_txt(sample_txt):
    input_data = InputDataSchema(
        file_name=sample_txt.name,
        file_base64=base64.b64encode(sample_txt.read_bytes()).decode("utf-8"),
    )
    result = await main_func(input_data)
    assert result.text.strip().lower() == "hello world!"
