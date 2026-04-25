import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Send email",
        description="Send email via Sendgrid",
        args_data={
            "to": "dmytro.buslov@gart.tech",
            "subject": "Meeting invite",
            "content": "<h1>Meeting</h1><br><p>Please, join</p>",
            "content_type": "html",
            "msg_for_reply": None,
            "auth": {
                "token": os.environ.get("SENDGRID_API_TOKEN", "<SENDGRID_API_TOKEN>"),
                "login": os.environ.get("SENDGRID_API_LOGIN", "<SENDGRID_API_LOGIN>"),
            },
            "files": [],
            "message_id": "<CAMoty+Yatj0=7iT5WDJL169ZYH6EFrWpM2uiFd8hUBoaEmJM_g@mail.gmail.com>",
        },
        returns_data={
            "was_set": True,
        },
    )
]
