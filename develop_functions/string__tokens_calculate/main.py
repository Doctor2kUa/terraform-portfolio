from typing import Literal, TypeAlias

import tiktoken
from pydantic import BaseModel, Field

MODELS_FOR_TOKENIZATION: TypeAlias = Literal["gpt-4o", "gpt-4", "gpt-3.5-turbo"]


class InputDataSchema(BaseModel):
    text: str = Field(..., description="Text to calculate tokens from.")
    model: MODELS_FOR_TOKENIZATION = Field(
        "gpt-4o", description="Model for tokenization."
    )


class OutputDataSchema(BaseModel):
    token_num: int = Field(..., description="Number of tokens in the text.")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Returns the number of tokens in a text string."""
    text = data.text
    encoding = tiktoken.encoding_for_model(data.model)
    res = len(encoding.encode(text))
    return OutputDataSchema(token_num=res)
