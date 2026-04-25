from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Add 1 day offset",
        description="Checks time offset handling for adding 1 day to a datetime.",
        args_data={
            "datetime": "2025-01-13T14:30:00",
            "timezone": "UTC",
            "offset": "1d",
        },
        returns_data={"datetime": "2025-01-14T14:30:00"},
    ),
    FunctionTestCasesDataSchema(
        title="Add 2 hours 30 minutes offset",
        description="Checks offset for 2 hours and 30 minutes.",
        args_data={
            "datetime": "2099-01-13T14:30:00",
            "timezone": "UTC",
            "offset": "2h 30m",
        },
        returns_data={"datetime": "2099-01-13T17:00:00"},
    ),
    FunctionTestCasesDataSchema(
        title="Add 1d 5h 10m 3s offset with timezone",
        description="Offset consisting of multiple time units, with timezone-aware datetime.",
        args_data={
            "datetime": "2024-10-31T01:30:00-05:00",
            "timezone": "UTC",
            "offset": "1d 5h 10m 3s",
        },
        returns_data={"datetime": "2024-11-01T11:40:03+00:00"},
    ),
    FunctionTestCasesDataSchema(
        title="Add 45 seconds offset",
        description="Checks processing if only seconds are added as offset.",
        args_data={
            "datetime": "2024-12-31T23:59:30",
            "timezone": "UTC",
            "offset": "45s",
        },
        returns_data={"datetime": "2025-01-01T00:00:15"},
    ),
]
