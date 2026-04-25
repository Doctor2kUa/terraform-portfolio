from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Substring present in string",
        description="Checks if the substring 'World' is correctly detected in the main string.",
        args_data={
            "string": "Hello, World!",
            "substring": "World",
        },
        returns_data={"result": True},
    ),
    FunctionTestCasesDataSchema(
        title="Substring not present in string",
        description="Checks that non-matching substring 'Python' returns False.",
        args_data={
            "string": "Hello, World!",
            "substring": "Python",
        },
        returns_data={"result": False},
    ),
]
