from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Left join of two dictionaries",
        description="In a left join, only keys from the first dictionary are present in the result.",
        args_data={
            "dictionary_1": {"a": 1},
            "dictionary_2": {"b": 2},
            "join_type": "left",
        },
        returns_data={"dictionary": {"a": 1}},
    )
]
