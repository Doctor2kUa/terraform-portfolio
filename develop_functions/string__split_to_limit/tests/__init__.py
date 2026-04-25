from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Split String to Maximum Token Limit",
        description="Split the sentence into chunks so each is at most 10 tokens.",
        args_data={
            "string": "The quick brown fox jumps over the lazy dog",
            "limit": 10,
        },
        returns_data={
            "response": [
                "The quick",
                "brown fox",
                "jumps",
                "over the",
                "lazy dog",
            ]
        },
    )
]
