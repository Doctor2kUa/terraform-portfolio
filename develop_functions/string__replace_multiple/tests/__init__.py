from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Replace Multiple Substrings using Dictionary",
        description="Replace keywords 'name' and 'age' in a sentence using a dictionary of replacements.",
        args_data={
            "string": "Hello name, you are age years old",
            "dictionary": {"name": "John", "age": "30"},
        },
        returns_data={"string_replaced": "Hello John, you are 30 years old"},
    )
]
