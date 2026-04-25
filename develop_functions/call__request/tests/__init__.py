from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Request Call",
        description="Request call. NOTE: you MUST have an active call",
        args_data={
            "integration_url": "https://core-1-1.gart.technology/integrations/integration-gt-web-calls",
            "chat_id": "user",
            "client_sid": "user",
        },
        returns_data={"success": True},
    )
]
