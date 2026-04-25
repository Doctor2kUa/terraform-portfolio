from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Set key-value pair in dictionary",
        description="Adds a new key-value pair to the dictionary and returns updated dictionary.",
        args_data={
            "dictionary": {"a": 1},
            "key": "b",
            "value": 2,
        },
        returns_data={"dictionary": {"a": 1, "b": 2}},
    )
]
