from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Remove Items by Keys from Dictionary",
        description="Remove the key 'b' from the input dictionary, returning only remaining keys.",
        args_data={"dictionary": {"a": 1, "b": 2, "c": 3}, "keys": ["b"]},
        returns_data={"dictionary": {"a": 1, "c": 3}},
    )
]
