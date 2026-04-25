from pydantic import BaseModel
from services_.ms_teams_sender import ms_teams_sender
from services_.utils.process_exception import process_exception


class InputDataSchema(BaseModel):
    conversation_id: str
    text: str
    client_app_id: str
    client_secret: str
    tenant_id: str


class OutputDataSchema(BaseModel):
    is_send: bool
    error: str | None = None


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    try:
        ms_teams_sender.run_clear_ms_teams_bot_adapter_data()
    except Exception as e:
        print(
            f"Error while starting clear task: {process_exception(e)}",
        )
    try:
        await ms_teams_sender.send_message(
            conversation_id=data.conversation_id,
            text=data.text,
            client_app_id=data.client_app_id,
            client_secret=data.client_secret,
            tenant_id=data.tenant_id,
        )
    except Exception as e:
        print(
            f"Error while sending message: {process_exception(e)}",
        )
        return OutputDataSchema(is_send=False, error=process_exception(e))

    return OutputDataSchema(is_send=True)
