from typing import Literal, TypeAlias

from pydantic import BaseModel, Field

ChatHistoryMessageType: TypeAlias = Literal["human", "ai", "system"]


class ChatHistoryMessage(BaseModel):
    message_type: ChatHistoryMessageType
    content: str


class InputDataSchema(BaseModel):
    chat_history: list[ChatHistoryMessage] = Field(
        ..., description="List of chat history messages."
    )
    number_of_last_messages: int | None = Field(
        None, description="Number of last messages to include in the output."
    )


class OutputDataSchema(BaseModel):
    chat_history_str: str = Field(
        ..., description="Formatted string representation of the chat history."
    )


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Convert chat history to string"""
    chat_history = data.chat_history
    number_of_last_messages = data.number_of_last_messages

    messages_slice = (
        chat_history[-number_of_last_messages:]
        if number_of_last_messages is not None
        else chat_history
    )
    messages_str = "-" + "\n-".join(
        [
            f"{msg.message_type.title()}: {msg.content}"
            for msg in messages_slice
            if msg.content
        ],
    )
    return OutputDataSchema(chat_history_str=messages_str)
