import re
from contextlib import suppress

from client import GoogleDocsClient
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    doc_url_or_id: str = Field(
        ..., description="The URL or ID of the document to insert into."
    )
    google_access_token: str = Field(
        ..., description="The access token to use for authentication."
    )


class OutputDataSchema(BaseModel):
    content: str | None = Field(..., description="The content of the document.")
    error: str | None = Field(None, description="Error message if any.")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    Get Google Doc content
    """
    doc_id = data.doc_url_or_id
    try:
        with suppress(Exception):
            match = re.search(r"/d/([a-zA-Z0-9-_]+)", doc_id)
            if match:
                doc_id = match.group(1)

        google_docs_client = GoogleDocsClient(data.google_access_token)

        return OutputDataSchema(
            content=(await google_docs_client.get_doc_content(doc_id))["content"],
            error=None,
        )
    except Exception as e:
        return OutputDataSchema(content=None, error=str(e))
