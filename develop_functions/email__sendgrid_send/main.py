import textwrap
import uuid
from typing import Literal, Optional

from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from pydantic import BaseModel, Field
from utils import get_text_from_html, text_to_html


class EmailFileSchema(BaseModel):
    name: str = Field(..., description="File name with extension, ex: file.pdf")
    content_b64: str = Field(..., description="Base64 encoded file content")


class ChatBotMessageForReply(BaseModel):
    message_id: Optional[str] = Field(
        None, description="ID of the message that this one is replying to"
    )
    conversation_id: Optional[str] = Field(
        None, description="ID representing the entire conversation thread"
    )
    references_message_ids: list[str] = Field(
        default_factory=list,
        description="List of message IDs that this message references (e.g., quoted or related messages)",
    )


class AuthSettings(BaseModel):
    login: str = Field(..., description="Login for authentication")
    token: str = Field(..., description="Token for authentication")


class InputDataSchema(BaseModel):
    to: str = Field(..., description="Email to which the message will be sent")
    subject: str = Field(..., description="Email subject")
    content: str = Field(..., description="Email content")
    content_type: Literal["text/plain", "text/html"] = Field(
        "text/plain", description="Email content type - plain or html"
    )
    files: list[EmailFileSchema] | None = Field(
        default_factory=list, description="List of files to attach to the email"
    )
    msg_for_reply: ChatBotMessageForReply | None = Field(
        None, description="Message to reply to"
    )

    auth: AuthSettings = Field(..., description="Authentication settings")


class OutputDataSchema(BaseModel):
    is_sent: bool
    details: str | None = None


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    Convert text to doc
    """
    sendgrid_url_send_message = "https://api.sendgrid.com/v3/mail/send"
    headers_data: dict[str, str] = {}
    attachments: list[dict] = []
    body = {}

    # set headers first
    if data.msg_for_reply:
        references_message_ids_str = " ".join(
            data.msg_for_reply.references_message_ids
        ).strip()
        references = (
            f"{references_message_ids_str} {data.msg_for_reply.message_id}".strip()
        )
        if data.msg_for_reply.message_id:
            headers_data["In-Reply-To"] = data.msg_for_reply.message_id
        if references:
            headers_data["References"] = references

    # set attachments
    attachments = [
        {
            "content": file_data.content_b64,
            "type": "application/octet-stream",
            "filename": file_data.name or uuid.uuid4(),
            "disposition": "attachment",
        }
        for file_data in data.files or []
    ]
    if data.content_type == "text/html":
        content = [
            {
                "type": "text/plain",
                "value": get_text_from_html(data.content),
            },
            {
                "type": "text/html",
                "value": data.content,
            },
        ]
    elif data.content_type == "text/plain":
        content = [
            {
                "type": "text/plain",
                "value": data.content,
            },
            {
                "type": "text/html",
                "value": text_to_html(data.content),
            },
        ]
    else:
        raise ValueError(f"Unsupported content type: {data.content_type}")

    # set main body data
    body = {
        "personalizations": [
            {
                "to": [{"email": data.to}],
                "subject": data.subject or "No Subject",
            },
        ],
        "from": {"email": data.auth.login},
        "content": content,
    }
    if attachments:
        body["attachments"] = attachments
    if headers_data:
        body["headers"] = headers_data

    is_sent = True
    details = None
    try:
        response = await httpx_manager.async_request(
            method=HTTPMethod.POST,
            url=sendgrid_url_send_message,
            headers={
                "Authorization": f"Bearer {data.auth.token}",
                "Content-Type": "application/json",
            },
            data_for_json=body,
        )

        if not (200 <= response.status_code < 300):
            msg = textwrap.dedent(
                f"""Response from MSG: {response.status_code},
                {response.text}.
                Response from MSG: {response}"""
            )
            print(
                f"Status is not 2xx while sending message to MSG: {msg}",
            )
            is_sent = False
            details = msg
    except Exception as e:
        print(
            f"Error while sending message to MSG: {e}",
            e,
        )
        is_sent = False
        details = str(e)

    return OutputDataSchema(is_sent=is_sent, details=details)
