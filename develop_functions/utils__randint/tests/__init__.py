from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Generate Random Integer in Range",
        description="Generate a pseudo-random integer value between 1 and 10, verifying that the result is of integer type.",
        args_data={"from_number": 1, "to_number": 10},
        returns_data={
            # Result will be a random integer: no literal check
        },
    )
]
