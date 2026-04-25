from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import (
    HTTPHeaderKey,
    HTTPHeaderValue,
    HTTPMethod,
)
from services_.utils.process_exception import process_exception


class WhatsAppUltraMsgSender:
    def __init__(self) -> None:
        self._send_request_url = (
            "https://api.ultramsg.com/instance{instance_id}/messages/chat"
        )
        self._request_headers = {
            HTTPHeaderKey.CONTENT_TYPE: HTTPHeaderValue.APPLICATION_URLENCODED,
        }
        self._request_data_token_key_name = "token"
        self._request_data_to_key_name = "to"
        self._request_data_body_key_name = "body"
        self._httpx_manager = httpx_manager

    async def send_message(
        self,
        instance_id: str,
        token: str,
        user_id: str,
        text: str,
    ) -> None:
        try:
            response = await self._httpx_manager.async_request(
                method=HTTPMethod.POST,
                url=self._create_request_url(instance_id),
                headers=self._request_headers,
                data=self._create_request_data(
                    token=token,
                    user_id=user_id,
                    text=text,
                ),
            )
            response.raise_for_status()
        except Exception as e:
            print(
                f"Error while sending message to WhatsApp UltraMsg: {process_exception(e)}",
            )
            raise

    def _create_request_url(self, instance_id: str) -> str:
        return self._send_request_url.format(instance_id=instance_id)

    def _create_request_data(
        self,
        token: str,
        user_id: str,
        text: str,
    ) -> dict[str, str]:
        return {
            self._request_data_token_key_name: token,
            self._request_data_to_key_name: user_id,
            self._request_data_body_key_name: text,
        }


whatsapp_ultramsg_sender = WhatsAppUltraMsgSender()
