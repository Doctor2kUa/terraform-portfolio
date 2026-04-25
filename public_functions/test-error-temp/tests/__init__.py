from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Test case 1",
        description="Test case 1",
        args_data={
            "param_1": "123",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Test case 2",
        description="Test case 2",
        args_data={
            "param_1": "2",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Test case 3",
        description="Test case 3",
        args_data={
            "param_1": "3",
        },
        returns_data={},
    ),
]
