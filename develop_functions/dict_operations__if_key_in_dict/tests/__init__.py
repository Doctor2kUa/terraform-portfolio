from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Check if Key Exists in Dictionary",
        description="Check that the key 'a' is present in the dictionary {a: 1}.",
        args_data={"dictionary": {"a": 1}, "key": "a"},
        returns_data={"result": True},
    )
]
