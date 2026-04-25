from pydantic import BaseModel, Field
from utils import extract_n_clear_page_html


class InputDataSchema(BaseModel):
    page_url: str = Field(..., description="The URL of the page to extract HTML from.")
    should_clear_html: bool = Field(
        True,
        description="Whether to clear HTML of header, footer, styles, scripts, etc.",
    )


class OutputDataSchema(BaseModel):
    page_content: str = Field(..., description="The extracted page HTML content.")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """
    Get/extract page html from the provided URL.
    If should_clear_html is True, the HTML will be cleared of the header, footer, styles, scripts, etc.
    """
    page_content = await extract_n_clear_page_html(
        data.page_url, data.should_clear_html
    )
    return OutputDataSchema(page_content=page_content)
