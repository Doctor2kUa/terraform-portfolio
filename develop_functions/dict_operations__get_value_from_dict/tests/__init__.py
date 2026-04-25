from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get Value From Dictionary by Key",
        description="Fetch value with key 'a' from dictionary",
        args_data={"dictionary": {"a": 1}, "key": "a", "default_value": None},
        returns_data={"value": 1},
    )
]
