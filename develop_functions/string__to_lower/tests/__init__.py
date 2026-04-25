from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Convert string to lowercase",
        description="Converts all uppercase characters in the string to lowercase.",
        args_data={"string": "HELLO WORLD"},
        returns_data={"string_formatted": "hello world"},
    )
]
