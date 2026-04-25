from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Echo values",
        description="Verifies that the echo function returns input values unchanged in result fields.",
        args_data={
            "value_1": True,
            "value_3": "asd",
        },
        returns_data={"result_1": True, "result_3": "asd"},
    )
]
