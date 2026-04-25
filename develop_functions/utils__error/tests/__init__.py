from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Test case 1",
        description="Test case 1",
        args_data={
            "param_1": "123",
        },
        returns_data={},
    )
]
