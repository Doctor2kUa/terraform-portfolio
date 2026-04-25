from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Add an element to a list",
        description="Checks that a new element is added to the end of an existing list.",
        args_data={
            "lst_obj": ["a", "b", "c"],
            "element": "d",
        },
        returns_data={
            "lst_obj": ["a", "b", "c", "d"],
        },
    )
]
