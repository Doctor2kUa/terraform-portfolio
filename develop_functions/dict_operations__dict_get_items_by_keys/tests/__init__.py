from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get Items from Dictionary by List of Keys",
        description="Fetch multiple key-value pairs from a dictionary by supplying a list of keys.",
        args_data={"dictionary": {"a": 1, "b": 2, "c": 3}, "keys": ["a", "c"]},
        returns_data={"dictionary": {"a": 1, "c": 3}},
    )
]
