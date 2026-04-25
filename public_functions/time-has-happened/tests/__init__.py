from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Date in the Past",
        description="Checks if function correctly identifies a past datetime (should be True).",
        args_data={"datetime": "13 Jan, 2025, 14:30"},
        returns_data={"has_happened": True},
    ),
    FunctionTestCasesDataSchema(
        title="Date in the Far Future",
        description="Checks if function correctly identifies a future datetime (should be False).",
        args_data={"datetime": "13 Jan, 2099, 14:30"},
        returns_data={"has_happened": False},
    ),
    FunctionTestCasesDataSchema(
        title="ISO Format Past Date",
        description="Checks with ISO 8601 datetime in the past.",
        args_data={"datetime": "2024-10-31T01:30:00.000-05:00"},
        returns_data={"has_happened": True},
    ),
    FunctionTestCasesDataSchema(
        title="ISO Format Future Date",
        description="Checks with ISO 8601 datetime in the future.",
        args_data={"datetime": "2099-10-31T01:30:00.000-05:00"},
        returns_data={"has_happened": False},
    ),
]
