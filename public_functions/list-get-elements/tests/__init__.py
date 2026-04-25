from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get Elements from List without Filter",
        description="Fetch all elements from a simple string list with no query filter.",
        args_data={"lst_obj": ["a", "b", "c"], "query": None},
        returns_data={"elements": ["a", "b", "c"]},
    ),
    FunctionTestCasesDataSchema(
        title="Get Filtered Elements from List Based on Query",
        description="Fetch a dictionary element from a list with nested filter checking both top-level and nested keys.",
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
        returns_data={
            "elements": [
                {"name": "John", "age": 30, "animal": {"name": "Tyson", "type": "cat"}}
            ]
        },
    ),
]
