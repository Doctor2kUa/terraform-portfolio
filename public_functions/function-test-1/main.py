from pydantic import BaseModel


class InputDataSchema(BaseModel):
    param_1: str


class OutputDataSchema(BaseModel):
    param_1: str


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    Function that returns error
    """
    1 / 0
    return OutputDataSchema(param_1="123")


if __name__ == "__main__":
    import asyncio

    data = InputDataSchema(
        param_1="123",
    )
    result = asyncio.run(main_func(data))
    print(result)
