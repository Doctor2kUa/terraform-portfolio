from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Remove Empty Values From Dictionary",
        description="Remove keys with empty string and None values from the dictionary.",
        args_data={"dictionary": {"a": 1, "b": "", "c": None}},
        returns_data={"dictionary": {"a": 1}},
    )
]
