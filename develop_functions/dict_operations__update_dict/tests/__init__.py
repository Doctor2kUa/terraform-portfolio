from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Update Dictionary by Merging",
        description="Merge two dictionaries so that items from both are present in the resulting dictionary.",
        args_data={"dictionary_1": {"a": 1}, "dictionary_2": {"b": 2}},
        returns_data={"dictionary": {"a": 1, "b": 2}},
    )
]
