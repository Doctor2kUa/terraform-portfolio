from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Strip whitespace from string",
        description="Strips both leading and trailing whitespaces from string input.",
        args_data={"string": "  Hello World! "},
        returns_data={"string_stripped": "Hello World!"},
    )
]
