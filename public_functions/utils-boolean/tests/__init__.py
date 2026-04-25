from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Boolean Utility Function",
        description="Test that passing integer value '10' results in a True boolean response.",
        args_data={"value": 10},
        returns_data={"result": True},
    )
]
