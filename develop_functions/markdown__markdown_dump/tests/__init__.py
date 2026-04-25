from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Dump dict as markdown text",
        description="Converts a dictionary into a simple markdown bulleted list.",
        args_data={"obj": {"key": "value"}},
        returns_data={"md_string": "* **key:** value"},
    )
]
