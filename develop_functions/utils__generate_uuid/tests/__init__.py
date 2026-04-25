from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Generate UUID with Underscore Separator",
        description="Generate a random UUID string containing underscores as separator.",
        args_data={"separator": "_", "numbers_amount": None},
        returns_data={
            # 'generated_uuid' should include the separator '_'
        },
    ),
    FunctionTestCasesDataSchema(
        title="Generate UUID with Only Numbers",
        description="Generate a UUID consisting strictly of 5 digits, verifying length and digit-only content.",
        args_data={"numbers_amount": 5},
        returns_data={
            # 'generated_uuid' should be 5 digits, digit-only string
        },
    ),
]
