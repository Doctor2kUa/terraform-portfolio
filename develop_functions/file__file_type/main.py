from typing import Literal, Optional

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    file_name: str = Field(..., description="File name with extension, ex: test.pdf")


class OutputDataSchema(BaseModel):
    file_type: Optional[Literal["image", "audio", "video", "document", None]] = Field(
        ..., description="File type or None if not recognizable"
    )


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    Determine the type of file and return it. Types include "image", "audio", "video", "document", or None
    """
    match data.file_name.split(".")[-1].lower():
        case "jpg" | "jpeg" | "png" | "gif" | "bmp" | "webp":
            res = "image"
        case "mp3" | "wav" | "flac" | "aac" | "ogg" | "m4a":
            res = "audio"
        case "mp4" | "mkv" | "mov" | "avi" | "flv" | "wmv" | "webm":
            res = "video"
        case "docx" | "doc" | "pdf":
            res = "document"
        case _:
            res = None
    return OutputDataSchema(file_type=res)
