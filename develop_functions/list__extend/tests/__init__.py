from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Extend List with New Elements",
        description="Append a new string element to the end of an existing list.",
        args_data={"lst_obj": ["a", "b", "c"], "list_to_add": ["d"]},
        returns_data={"lst_obj": ["a", "b", "c", "d"]},
    )
]
