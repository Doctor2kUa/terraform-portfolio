from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Replace email entity in string",
        description="Finds an email in the string and replaces it with the specified replacement.",
        args_data={
            "string": "Contact me at example@example.com",
            "entity": "email",
            "replace_with": "[EMAIL]",
        },
        returns_data={"string_replaced": "Contact me at [EMAIL]"},
    ),
    FunctionTestCasesDataSchema(
        title="Replace URL entity in string",
        description="Finds a URL in the string and replaces it with the specified replacement.",
        args_data={
            "string": "Visit my website at http://example.com",
            "entity": "url",
            "replace_with": "[URL]",
        },
        returns_data={"string_replaced": "Visit my website at [URL]"},
    ),
    FunctionTestCasesDataSchema(
        title="Replace number entity in string",
        description="Finds numbers in the string and replaces them with the specified replacement for all number segments.",
        args_data={
            "string": "My phone number is 123-456-7890",
            "entity": "number",
            "replace_with": "[NUMBER]",
        },
        returns_data={
            "string_replaced": "My phone number is [NUMBER]-[NUMBER]-[NUMBER]"
        },
    ),
]
