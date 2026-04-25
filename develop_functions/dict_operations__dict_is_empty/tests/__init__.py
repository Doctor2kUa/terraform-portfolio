from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Check if Dictionary is Empty",
        description="Test if an empty dictionary returns True for is-empty check.",
        args_data={"dictionary": {}},
        returns_data={"result": True},
    )
]
