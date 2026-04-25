import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Add to session",
        description="Add new data to current opened session",
        args_data={
            "integration_url": "https://core-1-1.gart.technology/integrations/integration-gt-realtime",
            "vendor_integration_url": "http://integration-gt-web-calls-service:8000/integrations/integration-gt-web-calls",
            "chat_id": "user",
            "session_id": "user",
            "system": "You're an assistant",
            "vendor_api_key": os.environ.get("OPENAI_API_KEY", "<API_KEY>"),
        },
        returns_data={"is_sent": True},
    )
]
