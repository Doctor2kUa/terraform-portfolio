import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Batch LLM call for cashier in a shop",
        description="Tests batch LLM interaction with a simulated conversation as a cashier.",
        args_data={
            "command": "Answer the best way possible",
            "role_description": "You are a cashier",
            "chat_history": [
                {"message_type": "human", "content": "Hi!"},
                {"message_type": "ai", "content": "Hi, how can I help you?"},
                {
                    "message_type": "human",
                    "content": "I need a bag of chips and zero cola",
                },
            ],
            "temperature": 0.7,
            "auth": {
                "openai_api_key": os.environ.get("OPENAI_API_KEY", "<API_KEY>"),
                "anthropic_api_key": os.environ.get("ANTHROPIC_API_KEY", "<API_KEY>"),
                "xai_api_key": os.environ.get("XAI_API_KEY", "<API_KEY>"),
                "google_api_key": os.environ.get("GOOGLE_API_KEY", "<API_KEY>"),
                "deepseek_api_key": os.environ.get("DEEPSEEK_API_KEY", "<API_KEY>"),
                "azure_openai_api_key": os.environ.get(
                    "AZURE_OPENAI_API_KEY", "<API_KEY>"
                ),
                "azure_endpoint": os.environ.get("AZURE_ENDPOINT", "<API_KEY>"),
                "azure_deployment": os.environ.get("AZURE_DEPLOYMENT", "<API_KEY>"),
                "azure_api_version": os.environ.get("AZURE_API_VERSION", "<API_KEY>"),
            },
            "model_name": "mocked",
        },
        returns_data={},  # Actual batch LLM result
    ),
]
