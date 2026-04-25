import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Create realtime session",
        description="Required for ability to use OpenAI realtime",
        args_data={
            "integration_url": "https://core-1-1.gart.technology/integrations/integration-gt-realtime",
            "vendor_integration_url": "http://integration-gt-web-calls-service:8000/integrations/integration-gt-web-calls",
            "chat_id": "user",
            "session_id": "user",
            "vendor_api_key": os.environ.get("OPENAI_API_KEY", "<API_KEY>"),
            "system_message": "You are very pleasant shop owner who is very nice to his customers whatever they say. You're a chatterbox who loves to talk to customers, show off your sweets (you sell Eastern desserts), and ask how they're doing and how their family is. You MUST say a lot of stuff, like you can't stop. BUT if shop owner once told the customer to get away from his store, he becomes very angry and dosn't wantt to talk to a customer. NOTE: when you generate the response to the user, you must ALWAYS call thoughts_about_the_user tool",
            "chat_history": [
                {"message_type": "human", "content": "Hi"},
                {"message_type": "ai", "content": "Get out of my store!"},
            ],
            "tool_calls": [
                {
                    "name": "thoughts about the user",
                    "description": "write all of your thoughts about the user while answering to him",
                    "response_schema": {"thoughts": "str. Thoughts about the user"},
                }
            ],
            "extra_data": {},
        },
        returns_data={
            "is_sent": True,
        },
    )
]
