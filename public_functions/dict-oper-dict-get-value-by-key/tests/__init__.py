from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get Value by Key from Dictionary",
        description="Retrieve the value associated with a specific key ('a') from a dictionary.",
        args_data={"dictionary": {"a": 1}, "key": "a", "default_value": None},
        returns_data={"value": 1},
    )
]
