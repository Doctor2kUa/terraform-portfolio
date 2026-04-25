import pytest
from main import ChatHistoryMessage, InputDataSchema, main_func


@pytest.mark.asyncio
async def test_chat_history_to_str():

    msg1 = ChatHistoryMessage(message_type="human", content="Hello!")
    msg2 = ChatHistoryMessage(message_type="ai", content="Hi, how can I assist you?")
    chat_history = [msg1, msg2]
    input_data = InputDataSchema(chat_history=chat_history, number_of_last_messages=1)
    result = main_func(input_data)
    assert "-Ai: Hi, how can I assist you?" in result.chat_history_str
