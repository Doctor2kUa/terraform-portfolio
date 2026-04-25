from datetime import datetime
from typing import Literal, TypeAlias

from pydantic import BaseModel, Field

ChatHistoryMessageType: TypeAlias = Literal["human", "ai", "system"]


class ChatHistoryMessage(BaseModel):
    message_type: ChatHistoryMessageType
    message_text: str = Field(
        ..., description="The message text to add to chat history"
    )
    audio_file_url: str = Field(..., description="Audio url ")
    created_at: str = Field(..., description="Created at datetime in iso")


class InputDataSchema(BaseModel):
    msg_text: str = Field(..., description="The message text to add to chat history")
    msg_type: ChatHistoryMessageType = Field(..., description="Type of the message")
    audio_file_url: str | None = Field(
        None, description="Audio data in base64 format. EXECUTOR_FILE_URL"
    )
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

    new_message = ChatHistoryMessage(
        message_type=msg_type,
        message_text=msg_text,
        audio_file_url=data.audio_file_url or "",
        created_at=datetime.now().isoformat(),
    )
    chat_history.append(new_message)
    return OutputDataSchema(chat_history=chat_history)
