import traceback

from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from httpx import HTTPStatusError
from pydantic import BaseModel


class ChatMessageFileSchema(BaseModel):
    file_name: str
    file_base64: str


class ChatMessageAudioSchema(BaseModel):
    audio_name: str
    audio_base64: str


class ChatMessageSchema(BaseModel):
    text: str | None = None
    files: list[ChatMessageFileSchema] | None = None
    audio: list[ChatMessageAudioSchema] | None = None


class InputDataSchema(BaseModel):
    integration_url: str
    chat_uid: str
    message: ChatMessageSchema
    is_history_request: bool | None = None


class OutputDataSchema(BaseModel):
    is_send: bool
    error: str | None = None


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    Convert text to doc
    """
    try:
        request_url_base = data.integration_url
        if not request_url_base.endswith("/"):
            request_url_base += "/"
        request_url = request_url_base + "send"
        data_dict = data.model_dump(exclude_none=True)
        data_dict.pop("integration_url", None)
        response = await httpx_manager.async_request(
            method=HTTPMethod.POST,
            url=request_url,
            data_for_json=data_dict,
            headers={"Content-Type": "application/json"},
        )
        response.raise_for_status()
    except Exception as e:
        if isinstance(e, HTTPStatusError):
            status_code = e.response.status_code
            try:
                error_content = e.response.json()
            except Exception:
                error_content = e.response.text
        else:
            status_code = None
            error_content = traceback.format_exc()

        return OutputDataSchema(
            is_send=False,
            error=f"Error in request for input_data - {data}: {status_code=} {error_content=}",
        )
    return OutputDataSchema(is_send=True)


if __name__ == "__main__":
    import json

    with open("input_schema.json", "w") as f:
        f.write(json.dumps(InputDataSchema.model_json_schema()))
    with open("output_schema.json", "w") as f:
        f.write(json.dumps(OutputDataSchema.model_json_schema()))
