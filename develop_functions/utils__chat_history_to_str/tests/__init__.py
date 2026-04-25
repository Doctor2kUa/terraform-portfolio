from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Convert Last AI Message from Chat History to String",
        description="Extract and convert the last AI message from the chat history to a string representation.",
        args_data={
            "chat_history": [
                {"message_type": "human", "content": "Hello!"},
                {"message_type": "ai", "content": "Hi, how can I assist you?"},
            ],
            "number_of_last_messages": 1,
        },
        returns_data={
            # Check that the result string contains '-Ai: Hi, how can I assist you?'
        },
    )
]
