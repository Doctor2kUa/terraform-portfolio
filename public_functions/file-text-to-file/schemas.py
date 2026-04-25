from typing import Literal

from pydantic import BaseModel, Field

TEXT_TYPE = Literal["plain", "html"]


class DocumentSettings(BaseModel):
    name: str = Field(..., description="Name of the document. Ex: file.pdf")
    content: str | list[dict]
    # TODO: implement plain for docx
    text_type: TEXT_TYPE = Field("plain", description="Type of the content")

    # pdf settings
    pdf_font_name: str = Field(
        "DejaVu",
        description=(
            "Name of the font. DejaVu supports cyrillic and latin."
            "Available fonts for cyrillic are: https://github.com/reingart/pyfpdf/releases"
        ),
    )
    pdf_font_size: int = 14

    # xlsx settings
    xlsx_sheet_name: str = Field("Sheet1", description="Name of the sheet")
    xlsx_headers_color: str = Field("F7D9C4", description="Color of the headers")
