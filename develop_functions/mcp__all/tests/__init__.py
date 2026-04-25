from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Echo values in MCP function",
        description="Verifies MCP all returns input test values unchanged in their respective results.",
        args_data={
            "value_1": True,
            "value_3": "asd",
        },
        returns_data={"result_1": True, "result_3": "asd"},
    )
]
