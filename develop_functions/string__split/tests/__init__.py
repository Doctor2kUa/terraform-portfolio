from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Split String by Separator",
        description="Split a string of comma-separated fruit names into a list of strings.",
        args_data={"string": "apple,banana,cherry", "separator": ","},
        returns_data={"string_split": ["apple", "banana", "cherry"]},
    )
]
