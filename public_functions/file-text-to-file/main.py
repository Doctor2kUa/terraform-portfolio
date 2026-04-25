import base64

from document_generator import DocumentGenerator
from pydantic import BaseModel, Field
from schemas import TEXT_TYPE, DocumentSettings


class InputDataSchema(BaseModel):
    content: str | list[dict] = Field(
        ...,
        description="Text content to convert to a file. str: for .pdf, .docx. list[dict]: for .xlsx.",
    )
    file_name: str = Field("file.pdf", description="File name with extension")
    text_type: TEXT_TYPE = Field("plain", description="Text type: plain or html")


class OutputDataSchema(BaseModel):
    file_base64: str = Field(..., description="Unique identifier of the created file")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    Convert text content to a file and return base64
    Supports html conversion to document structure. Supported formats for html: .docx
    """
    parts = data.file_name.split(".")
    file_ext = parts[-1] if len(parts) > 1 else ""
    document_instance = DocumentGenerator(
        DocumentSettings(
            name=data.file_name, content=data.content, text_type=data.text_type
        ),
    )
    if file_ext == "pdf":
        file_bytes = document_instance.generate_pdf()
    elif file_ext == "xlsx":
        raise NotImplementedError("XLSX is not supported yet")
    #     file_bytes = document_instance.generate_xlsx()
    elif file_ext in ["docx", "doc"]:
        file_bytes = document_instance.generate_docx()
    elif file_ext == "txt":
        file_bytes = document_instance.generate_txt()
    else:
        raise NotImplementedError("Text to file is not supported for this file type")
    return OutputDataSchema(file_base64=base64.b64encode(file_bytes).decode("utf-8"))
