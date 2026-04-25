from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Execute custom async code and return result",
        description="Runs a short async code snippet that calculates the sum of two arguments.",
        args_data={
            "code_str": """async def sum(a, b):\n    return a + b\nreturn await sum(1, 2)""",
        },
        returns_data={"result": 3},
    )
]
