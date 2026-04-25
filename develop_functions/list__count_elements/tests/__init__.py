from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Count Elements in List (No Query)",
        description="Count the total elements in a simple list without filtering.",
        args_data={"lst_obj": ["a", "b", "c"], "query": None},
        returns_data={"count": 3},
    ),
    FunctionTestCasesDataSchema(
        title="Count Elements with Query",
        description="Count matching elements in list of dictionaries based on a compound filter.",
        args_data={
            "lst_obj": [
                {"name": "John", "age": 30, "animal": {"name": "Tyson", "type": "cat"}},
                {"name": "Jane", "age": 25, "animal": {"name": "Max", "type": "dog"}},
                {
                    "name": "Bob",
                    "age": 40,
                    "animal": {"name": "Charlie", "type": "cat"},
                },
            ],
            "query": {"name": "John", "animal.name": "Tyson"},
        },
        returns_data={"count": 1},
    ),
]
