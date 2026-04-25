import json
import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Run llm",
        description="Run LLM with all params (almost)",
        args_data={
            "command": "Answer the best way possible. Your name is {llm_name} - say it",
            "role_description": "You are a cashier",
            "variables": {
                "llm_name": "Dummy LLM",
                "name": "Dmitry",
            },
            "chat_history": [
                {"message_type": "human", "content": "Hi!"},
                {"message_type": "ai", "content": "Hi, how can I help you?"},
                {
                    "message_type": "human",
                    "content": "I need a bag of chips and zero cola",
                },
            ],
            "user_message": "And, by the way, a chewing gum",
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
            "model_name": "gpt-4.1",
            "should_wait_when_rate_limit_exceeded": True,
            "should_add_human_ai_msgs_to_chat_history": True,
            "response_structure": {"response": "str. Response"},
            "max_requests_trials": 2,
            "streaming_callback_url": None,
            "files_base64": None,
        },
        returns_data={
            "response": {
                "response": "Here're your groceries",
            },
            "chat_history": [
                {"message_type": "human", "content": "Hi!"},
                {"message_type": "ai", "content": "Hi, how can I help you?"},
                {
                    "message_type": "human",
                    "content": "I need a bag of chips and zero cola",
                },
                {
                    "message_type": "ai",
                    "content": json.dumps(
                        {
                            "response": "Here're your groceries",
                        }
                    ),
                },
            ],
        },
    )
]
