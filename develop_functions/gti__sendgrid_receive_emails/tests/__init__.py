import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Send request",
        description="Send request to Sendgrid to receive emails",
        args_data={
            "integration_url": "https://corev4.gart.technology/integrations/integration-sendgrid-mail",
            "token": os.environ.get("SENDGRID_API_TOKEN", "<SENDGRID_API_TOKEN>"),
            "login": os.environ.get("SENDGRID_API_LOGIN", "<SENDGRID_API_LOGIN>"),
        },
        returns_data={
            "was_set": True,
        },
    )
]
