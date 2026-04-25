from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Close session",
        description="Close session with realtime",
        args_data={
            "integration_url": "https://core-1-1.gart.technology/integrations/integration-gt-realtime",
            "session_id": "user",
        },
        returns_data={"is_sent": True},
    )
]
