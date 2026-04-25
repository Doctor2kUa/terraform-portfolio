from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Create Dictionary from Two Lists",
        description="Combine two lists (keys and values) into a Python dictionary.",
        args_data={"keys": ["a", "b"], "values": [1, 2]},
        returns_data={"dictionary": {"a": 1, "b": 2}},
    )
]
