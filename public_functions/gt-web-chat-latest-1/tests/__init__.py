from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="GT Web Chat Check",
        description="Sending a message to GT Web Chat.",
        args_data={
            "integration_url": "https://core-1-1.gart.technology/integrations/integration-gt-web-chat",
            "chat_uid": "a95ba503754f4d7291c6ca9e48c3320d",
            "message": {
                "text": "hello world!",
            },
            "is_history_request": False,
        },
        returns_data={"is_sent": True},
    )
]
