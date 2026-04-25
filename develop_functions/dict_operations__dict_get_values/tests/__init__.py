from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get all values from dictionary",
        description="Extracts all values from a flat dictionary and returns as a list.",
        args_data={"dictionary": {"a": 1, "b": 2}},
        returns_data={"values": [1, 2]},
    )
]
