from typing import Literal, TypeAlias

from pydantic import BaseModel, Field

ChatHistoryMessageType: TypeAlias = Literal["human", "ai", "system"]


class ChatHistoryMessage(BaseModel):
    message_type: ChatHistoryMessageType
    content: str


class InputDataSchema(BaseModel):
    msg_text: str = Field(..., description="The message text to add to chat history")
    msg_type: ChatHistoryMessageType = Field(..., description="Type of the message")
    chat_history: list[ChatHistoryMessage] | None = Field(
        None, description="Chat history list"
    )


class OutputDataSchema(BaseModel):
    chat_history: list[ChatHistoryMessage] = Field(
        ..., description="New chat history list"
    )


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Add message to chat history"""
    msg_text = data.msg_text
    msg_type = data.msg_type
    chat_history = data.chat_history or []

    allowed_msg_types = ["human", "ai", "system"]
    if msg_type not in allowed_msg_types:
        raise ValueError(f"Message type {msg_type} is NOT allowed")

    chat_history.append({"message_type": msg_type, "content": msg_text})
    return OutputDataSchema(chat_history=chat_history)
