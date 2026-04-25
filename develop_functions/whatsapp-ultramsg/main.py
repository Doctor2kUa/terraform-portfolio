from pydantic import BaseModel
from services_.utils.process_exception import process_exception
from services_.whatsapp_ultramsg_sender import whatsapp_ultramsg_sender


class InputDataSchema(BaseModel):
    instance_id: str
    token: str
    user_id: str
    text: str


class OutputDataSchema(BaseModel):
    is_send: bool
    error: str | None = None


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    try:
        await whatsapp_ultramsg_sender.send_message(
            instance_id=data.instance_id,
            token=data.token,
            user_id=data.user_id,
            text=data.text,
        )
    except Exception as e:
        print(
            f"Error while sending message: {process_exception(e)}",
        )
        return OutputDataSchema(is_send=False, error=process_exception(e))

    return OutputDataSchema(is_send=True)
