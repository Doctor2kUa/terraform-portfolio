from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Load valid JSON string",
        description="Successfully parses a well-formed JSON string into a Python object.",
        args_data={"text": '{"key": "value"}'},
        returns_data={"loaded_data": {"key": "value"}},
    ),
    FunctionTestCasesDataSchema(
        title="Return default value on JSON parse error",
        description="Returns a default value if the JSON parsing fails due to malformed text.",
        args_data={"text": '"key": "value"}', "default": "No val"},
        returns_data={"loaded_data": "No val"},
    ),
]
