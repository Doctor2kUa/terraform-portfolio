import re
from contextlib import suppress
from typing import Literal

from client import GoogleDocsClient
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    doc_url_or_id: str = Field(
        ..., description="The URL or ID of the document to insert into."
    )
    text: str = Field(..., description="The text to insert into the document.")
    loc: Literal["start", "end", "after"] = Field(
        ...,
        description="The location to insert the document, ex: 'start', 'end', 'after'.",
    )
    loc_text: str | None = Field(
        None,
        description="The text which is used to identify the position 'after'. Required if loc is 'after'.",
    )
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
    Get Google Doc content
    """
    doc_id = data.doc_url_or_id
    try:
        with suppress(Exception):
            match = re.search(r"/d/([a-zA-Z0-9-_]+)", doc_id)
            if match:
                doc_id = match.group(1)

        google_docs_client = GoogleDocsClient(data.google_access_token)
        match data.loc:
            case "start":
                index = 1
            case "end":
                index = await google_docs_client.get_document_end_index(doc_id)
            case "after":
                _, index = (
                    await google_docs_client.get_document_specific_text_start_n_end_index(
                        doc_id, data.loc_text
                    )
                )

        if index is None:
            raise ValueError("The text was not found in the document")

        await google_docs_client.insert_text(doc_id, data.text, index)

        return OutputDataSchema(was_edited=True, error=None)
    except Exception as e:
        return OutputDataSchema(was_edited=False, error=str(e))
