from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get items whose value contains a specified key",
        description="Filters dictionary, returning only items whose value is a dict with the specified key present.",
        args_data={"dictionary": {"a": {"inner_key": 1}, "b": 2}, "key": "inner_key"},
        returns_data={"dictionary": {"a": {"inner_key": 1}}},
    )
]
