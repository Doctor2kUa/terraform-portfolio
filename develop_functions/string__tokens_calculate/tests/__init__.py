from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Calculate Tokens in Text",
        description="Count the number of space-delimited tokens in a short sentence.",
        args_data={"text": "Hello, how are you?"},
        returns_data={"token_num": 6},
    )
]
