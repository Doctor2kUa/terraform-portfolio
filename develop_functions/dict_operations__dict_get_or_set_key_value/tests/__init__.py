from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get or Set Key-Value in Dictionary",
        description="Add a key-value pair to the dictionary if the key does not exist",
        args_data={"dictionary": {"a": 1}, "key": "b", "value": 2},
        returns_data={"key_value": {"a": 1, "b": 2}},
    )
]
