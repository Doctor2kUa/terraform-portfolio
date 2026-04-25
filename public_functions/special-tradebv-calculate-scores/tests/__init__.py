from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Add Human Message to Chat History",
        description="Add the message 'hello' of type 'human' to a chat history array and verify correct formatting.",
        args_data={"msg_text": "hello", "msg_type": "human"},
        returns_data={"chat_history": [{"message_type": "human", "content": "hello"}]},
    )
]
