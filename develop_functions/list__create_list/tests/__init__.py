from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Create List From Comma-Separated Elements",
        description="Convert a comma-separated string into a Python list.",
        args_data={"elements": "a,b,c"},
        returns_data={"list_obj": ["a", "b", "c"]},
    )
]
