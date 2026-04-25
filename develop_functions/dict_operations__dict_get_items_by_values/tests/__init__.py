from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get dictionary items by matching values",
        description="Returns key-value pairs where the value is one of the values in the provided list.",
        args_data={
            "dictionary": {"a": 1, "b": 2, "c": 3},
            "values": [1, 3],
        },
        returns_data={"dictionary": {"a": 1, "c": 3}},
    )
]
