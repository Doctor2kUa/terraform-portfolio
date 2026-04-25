from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Get Pretty Date in UTC, Full Format",
        description="Return the current UTC datetime in a human-readable pretty format including time.",
        args_data={
            "only_date": False,
            "delta": 0,
            "formating": "pretty",
            "timezone": "UTC",
        },
        returns_data={
            # e.g., "formatted_date": "Tuesday, January 01, 2024 at 10:00 AM"
        },
    ),
    FunctionTestCasesDataSchema(
        title="Get Pretty Date in UTC, Date Only",
        description="Return the current UTC date in a pretty human format, date only.",
        args_data={
            "only_date": True,
            "delta": 60,
            "formating": "pretty",
            "timezone": "UTC",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Get Standard Date in Europe/Moscow, Include Delta",
        description="Return the current time in Europe/Moscow in short standard format, shifted by -60 minutes.",
        args_data={
            "only_date": False,
            "delta": -60,
            "formating": "standard",
            "timezone": "Europe/Moscow",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Get Standard Date in Europe/Moscow, Date Only",
        description="Return the current date in Europe/Moscow in standard format, date only.",
        args_data={
            "only_date": True,
            "delta": 0,
            "formating": "standard",
            "timezone": "Europe/Moscow",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Get Timestamp Date Format UTC",
        description="Return the current UTC time as a UNIX timestamp float.",
        args_data={
            "only_date": False,
            "delta": 0,
            "formating": "timestamp",
            "timezone": "UTC",
        },
        returns_data={},
    ),
    FunctionTestCasesDataSchema(
        title="Invalid Timezone Raises Exception",
        description="Passing 'Invalid/Timezone' raises an exception.",
        args_data={"formating": "timestamp", "timezone": "Invalid/Timezone"},
        returns_data={},  # raises exception
    ),
]
