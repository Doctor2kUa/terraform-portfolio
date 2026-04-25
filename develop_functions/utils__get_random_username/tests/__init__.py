from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get random username with defined number of words",
        description="Checks that a random username consists of the requested number of hyphen-separated words.",
        args_data={"words_num": 4},
        returns_data={},  # Actual result is dynamic but should contain exactly 4 words
    )
]
