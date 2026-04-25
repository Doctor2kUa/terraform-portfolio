from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    number1: float = Field(..., description="The first number for the operation")
    number2: float = Field(..., description="The second number for the operation")
    operation: str = Field(
        ..., description="The operation to perform: +, -, *, /, **, %, //"
    )


class OutputDataSchema(BaseModel):
    result: float = Field(..., description="The result of the operation")


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """
    Perform a mathematical operation on two numbers.
    Supported operations are addition (+), subtraction (-), multiplication (*), division (/),
    exponentiation (**), modulus (%), and floor division (//).
    """
    number1 = data.number1
    number2 = data.number2
    operation = data.operation

    if operation == "+":
        result = number1 + number2
    elif operation == "-":
        result = number1 - number2
    elif operation == "*":
        result = number1 * number2
    elif operation == "/":
        if number2 == 0:
            raise ValueError("Cannot divide by zero")
        result = number1 / number2
    elif operation == "**":
        result = number1**number2
    elif operation == "%":
        if number2 == 0:
            raise ValueError("Cannot calculate modulus with zero")
        result = number1 % number2
    elif operation == "//":
        if number2 == 0:
            raise ValueError("Cannot perform floor division by zero")
        result = number1 // number2
    else:
        raise ValueError("Invalid operation")

    return OutputDataSchema(result=result)
