from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Replace Substring in String",
        description="Replace the substring 'World' with 'Python' in the phrase 'Hello World'.",
        args_data={
            "string": "Hello World",
            "old_value": "World",
            "new_value": "Python",
        },
        returns_data={"string_replaced": "Hello Python"},
    )
]
