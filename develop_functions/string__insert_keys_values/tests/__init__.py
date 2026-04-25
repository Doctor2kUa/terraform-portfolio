from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Format String with Key-Value Pair",
        description="Insert the value 'John' for the key 'name' into the string template.",
        args_data={"string": "Hello, {name}!", "key": "name", "value": "John"},
        returns_data={"string_formatted": "Hello, John!"},
    )
]
