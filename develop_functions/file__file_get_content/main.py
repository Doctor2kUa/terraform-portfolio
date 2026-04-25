import base64

from consts import AVAILABLE_FILES_EXTENSIONS
from document_parser import DocumentParser
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    file_name: str = Field(
        ...,
        description=f"Name of the file. Extensions supported: {AVAILABLE_FILES_EXTENSIONS}",
    )
    file_base64: str = Field(
        ..., description="Unique identifier of the file to get content from."
    )


class OutputDataSchema(BaseModel):
    text: str = Field(..., description="Content of the file")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    Retrieve the content of the file
    """
    content_bytes = base64.b64decode(data.file_base64)
    file_filename = data.file_name.replace(" ", "_")
    res = DocumentParser().parse(
        file_filename,
        content_bytes,
        "string",
    )
    return OutputDataSchema(text=res)
