from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Addition Operation",
        description="Add two numbers (5 + 3)",
        args_data={"number1": 5, "number2": 3, "operation": "+"},
        returns_data={"result": 8},
    ),
    FunctionTestCasesDataSchema(
        title="Subtraction Operation",
        description="Subtract two numbers (5 - 3)",
        args_data={"number1": 5, "number2": 3, "operation": "-"},
        returns_data={"result": 2},
    ),
    FunctionTestCasesDataSchema(
        title="Multiplication Operation",
        description="Multiply two numbers (5 * 3)",
        args_data={"number1": 5, "number2": 3, "operation": "*"},
        returns_data={"result": 15},
    ),
    FunctionTestCasesDataSchema(
        title="Division Operation",
        description="Divide two numbers (6 / 3)",
        args_data={"number1": 6, "number2": 3, "operation": "/"},
        returns_data={"result": 2},
    ),
    FunctionTestCasesDataSchema(
        title="Division by Zero Should Raise Error",
        description="Attempt division by zero (6 / 0), expecting ValueError.",
        args_data={"number1": 6, "number2": 0, "operation": "/"},
        returns_data={},  # Exception expected
    ),
    FunctionTestCasesDataSchema(
        title="Exponentiation Operation",
        description="Raise 5 to the power of 3",
        args_data={"number1": 5, "number2": 3, "operation": "**"},
        returns_data={"result": 125},
    ),
    FunctionTestCasesDataSchema(
        title="Modulus Operation",
        description="Calculate modulus of 5 % 3",
        args_data={"number1": 5, "number2": 3, "operation": "%"},
        returns_data={"result": 2},
    ),
    FunctionTestCasesDataSchema(
        title="Modulus by Zero Should Raise Error",
        description="Attempt modulus operation with divisor of zero, expecting ValueError.",
        args_data={"number1": 5, "number2": 0, "operation": "%"},
        returns_data={},  # Exception expected
    ),
    FunctionTestCasesDataSchema(
        title="Floor Division Operation",
        description="Perform integer division (floor division) 5 // 3",
        args_data={"number1": 5, "number2": 3, "operation": "//"},
        returns_data={"result": 1},
    ),
    FunctionTestCasesDataSchema(
        title="Floor Division by Zero Should Raise Error",
        description="Attempt floor division with divisor zero, expecting ValueError.",
        args_data={"number1": 5, "number2": 0, "operation": "//"},
        returns_data={},  # Exception expected
    ),
    FunctionTestCasesDataSchema(
        title="Invalid Operation Should Raise Error",
        description="Supply an invalid operation and expect a ValueError.",
        args_data={"number1": 5, "number2": 3, "operation": "invalid"},
        returns_data={},  # Exception expected
    ),
]
