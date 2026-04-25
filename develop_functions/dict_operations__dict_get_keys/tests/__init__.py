from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get Keys from Dictionary",
        description="Obtain all keys from a dictionary with known key-value pairs.",
        args_data={"dictionary": {"a": 1, "b": 2}},
        returns_data={"keys": ["a", "b"]},
    )
]
