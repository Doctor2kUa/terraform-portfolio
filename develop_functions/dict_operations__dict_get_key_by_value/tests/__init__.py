from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get Dictionary Key by Value",
        description="Find the key in a dictionary where the value is 1.",
        args_data={"dictionary": {"a": 1}, "value": 1, "default_value": None},
        returns_data={"key": "a"},
    )
]
