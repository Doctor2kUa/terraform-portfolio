from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="JSON Dump with Indentation",
        description="Convert a Python dictionary {'key': 'value'} to a JSON string with 4-space indentation.",
        args_data={"obj": {"key": "value"}, "indent": 4},
        returns_data={"json_str": '{\n    "key": "value"\n}'},
    )
]
