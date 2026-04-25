from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Insert dictionary values into formatted string",
        description="Fills in placeholders in the input string with values from a provided dictionary.",
        args_data={"string": "Hello, {name}!", "dict_of_values": {"name": "John"}},
        returns_data={"string_formatted": "Hello, John!"},
    )
]
