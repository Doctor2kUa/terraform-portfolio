import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="MS Teams",
        description="Send message to MS Teams",
        args_data={
            "conversation_id": "123312",
            "text": "hello",
            "client_app_id": os.environ.get(
                "MS_TEAMS_CLIENT_APP_ID", "<MS_TEAMS_CLIENT_APP_ID>"
            ),
            "client_secret": os.environ.get(
                "MS_TEAMS_CLIENT_SECRET", "<MS_TEAMS_CLIENT_SECRET>"
            ),
            "tenant_id": os.environ.get("MS_TEAMS_TENANT_ID", "<MS_TEAMS_TENANT_ID>"),
        },
        returns_data={"is_send": True},
    )
]
