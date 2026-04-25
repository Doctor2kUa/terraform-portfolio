import random

from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    from_number: int = Field(0, description="From number in range.")
    to_number: int = Field(100, description="To number in range.")


class OutputDataSchema(BaseModel):
    random_number: int = Field(..., description="Generated random number.")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Generate a random number in range"""
    random_number = random.randint(data.from_number, data.to_number)
    return OutputDataSchema(random_number=random_number)
