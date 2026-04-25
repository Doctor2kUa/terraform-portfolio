from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Remove element from list",
        description="Removes first occurrence of a specified element from a list.",
        args_data={
            "lst_obj": ["a", "b", "c"],
            "element": "b",
        },
        returns_data={"lst_obj": ["a", "c"]},
    )
]
