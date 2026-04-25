from coolname import generate_slug
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    words_num: int = Field(
        3, description="Number of words to generate for the username.", ge=2, le=5
    )


class OutputDataSchema(BaseModel):
    random_username: str = Field(
        ..., description="Generated random username based on number of words specified."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Generate random username"""
    words_num = data.words_num
    words_num_to_convert = words_num
    match words_num:
        case 5:
            words_num_to_convert = 4
    res = generate_slug(words_num_to_convert)
    match words_num:
        case 4:
            res = res.replace("-of-", "-")
    return OutputDataSchema(random_username=res)
