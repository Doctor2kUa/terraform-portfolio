import re
from contextlib import suppress

from client import GoogleDocsClient
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    doc_url_or_id: str = Field(
        ..., description="The URL or ID of the document to insert into."
    )
    text: str = Field(..., description="The text to insert into the document.")
    google_access_token: str = Field(
        ..., description="The access token to use for authentication."
    )


class OutputDataSchema(BaseModel):
    was_edited: bool = Field(
        ..., description="True if the document was edited, False otherwise."
    )
    error: str | None = Field(None, description="Error message if any.")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    Delete text from google doc
    """
    doc_id = data.doc_url_or_id
    try:
        with suppress(Exception):
            match = re.search(r"/d/([a-zA-Z0-9-_]+)", doc_id)
            if match:
                doc_id = match.group(1)

        google_docs_client = GoogleDocsClient(data.google_access_token)
        start_index, end_index = (
            await google_docs_client.get_document_specific_text_start_n_end_index(
                doc_id, data.text
            )
        )

        if not start_index or not end_index:
            raise ValueError("The text was not found in the document")

        await google_docs_client.delete_text_by_index(doc_id, start_index, end_index)

        return OutputDataSchema(was_edited=True, error=None)
    except Exception as e:
        return OutputDataSchema(was_edited=False, error=str(e))
