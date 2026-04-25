import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Send message",
        description="Send message to WhatsApp",
        args_data={
            "instance_id": os.environ.get(
                "WHATSAPP_ULTRAMSG_INSTANCE_ID", "<WHATSAPP_ULTRAMSG_INSTANCE_ID>"
            ),
            "token": os.environ.get(
                "WHATSAPP_ULTRAMSG_TOKEN", "<WHATSAPP_ULTRAMSG_TOKEN>"
            ),
            "user_id": "12321123312",
            "text": "hello!",
        },
        returns_data={"is_send": True},
    )
]
