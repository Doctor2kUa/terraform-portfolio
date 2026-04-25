from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Wait for a Period in Seconds",
        description="Wait for exactly one second and return the number of waited seconds.",
        args_data={"time_period": 1},
        returns_data={"seconds": 1},
    ),
    FunctionTestCasesDataSchema(
        title="Convert Time String to Total Seconds",
        description="Convert a composite time string (2d 1m 3s) to an integer representing total seconds.",
        args_data={"time_str": "2d 1m 3s"},
        returns_data={"seconds": 172863},
    ),
]
