import re

from consts import PATTERN_EMAIL_ON_WROTE_LIST
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    email_body: str = Field(
        ..., description="Email body from which to extract content."
    )


class OutputDataSchema(BaseModel):
    clean_email_body: str = Field(..., description="Extracted clean email body.")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Extract text from email body"""
    email_body = data.email_body

    for regex in PATTERN_EMAIL_ON_WROTE_LIST:
        if any(re.findall(regex, email_body)):
            split_res = re.split(regex, email_body)
            if split_res:
                email_body = split_res[0]

    return OutputDataSchema(clean_email_body=email_body)
