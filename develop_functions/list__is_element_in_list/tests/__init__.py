from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Check if Element is in List",
        description="Verify that 'b' is present in the provided list.",
        args_data={"lst_obj": ["a", "b", "c"], "element": "b"},
        returns_data={"result": True},
    )
]
