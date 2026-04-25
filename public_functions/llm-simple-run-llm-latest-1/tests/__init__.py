import json
import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Simple Run llm",
        description="Simple Run LLM with little params",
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
            "user_message": "And, by the way, a chewing gum",
            "openai_api_key": os.environ.get("OPENAI_API_KEY", "<API_KEY>"),
            "model_name": "gpt-4.1",
            "response_structure": {"response": "str. Response"},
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
