import random
import uuid

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    separator: str = Field("-", description="Separator for formatting the UUID.")
    numbers_amount: int | None = Field(
        None,
        description="Amount of numbers to form UUID. If present, generate a number UUID, else generate a standard UUID.",
    )


class OutputDataSchema(BaseModel):
    generated_uuid: str = Field(..., description="Generated UUID.")


def _generate_random_number_with_digits(digits: int) -> int:
    """Generate a random integer with the specified number of digits"""
    if digits < 1:
        raise ValueError("Number of digits must be at least 1")

    lower_bound = 10 ** (digits - 1)
    upper_bound = 10**digits - 1
    # Generate a random integer within the range
    return random.randint(lower_bound, upper_bound)


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Generate a random UUID"""
    separator = data.separator
    numbers_amount = data.numbers_amount

    if numbers_amount is not None:
        if numbers_amount < 1:
            raise ValueError("numbers_amount must be >= 1")
        uuid_ = str(_generate_random_number_with_digits(numbers_amount))
    else:
        uuid_ = str(uuid.uuid4()).replace("-", separator)

    return OutputDataSchema(generated_uuid=uuid_)
