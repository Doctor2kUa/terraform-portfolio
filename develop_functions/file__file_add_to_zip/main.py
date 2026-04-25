import base64
import zipfile
from io import BytesIO

from pydantic import BaseModel, Field


class FileDataSchema(BaseModel):
    file_base64: str = Field(..., description="Base64 encoded file data")
    file_name: str = Field(..., description="File name")


class InputDataSchema(BaseModel):
    files_base64: list[FileDataSchema] = Field(
        ..., description="List of base64 encoded files to add to zip"
    )


class OutputDataSchema(BaseModel):
    archive: str = Field(..., description="Base64 encoded zip archive")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    Add files to a zip archive
    """
    file_bytes_list: list[tuple] = []
    for file_data in data.files_base64:
        file_bytes_list.append(
            (
                file_data.file_name,
                base64.b64decode(file_data.file_base64),
            ),
        )

    zip_buffer = BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for file_data in file_bytes_list:
            filename, file_bytes = file_data
            zip_file.writestr(filename, file_bytes)
    return OutputDataSchema(
        archive=base64.b64encode(zip_buffer.getvalue()).decode("utf-8")
    )
