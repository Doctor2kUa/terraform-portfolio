from asyncio import Task, create_task
from asyncio import sleep as async_sleep
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from botbuilder.core import (  # type: ignore[import-untyped]
    BotFrameworkAdapter,
    BotFrameworkAdapterSettings,
    TurnContext,
)
from botbuilder.schema import ChannelAccount, ConversationAccount, ConversationReference
from services_.utils.process_exception import process_exception


@dataclass(frozen=True)
class MsTeamsSenderConfig:
    client_app_id: str
    client_secret: str
    tenant_id: str


@dataclass
class MsTeamsBotFrameworkAdapterData:
    bot_adapter: BotFrameworkAdapter
    exp: int


class MsTeamsSender:
    def __init__(self) -> None:
        self.is_running_clear_task = False
        self._bot_adapter_expiration_seconds = 60 * 60 * 12  # 12 hours
        self._bot_adapter_expiration_limit_seconds = 600  # 10 minutes
        self._ms_teams_bot_adapter_data: dict[
            MsTeamsSenderConfig, MsTeamsBotFrameworkAdapterData
        ] = {}
        self._service_url = "https://smba.trafficmanager.net/amer/{tenant_id}/"

        # self._access_token_key_name = "access_token"
        # self._get_access_token_url = (
        #     "https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
        # )
        # self._access_token_request_data = {
        #     "grant_type": "client_credentials",
        #     "client_id": "",
        #     "client_secret": "",
        #     "scope": "https://graph.microsoft.com/.default",
        # }
        #
        # self._attachment_file_content_type = (
        #     "application/vnd.microsoft.teams.file.download.info"
        # )
        # self._attachment_file_download_url_key_name = "downloadUrl"
        # self._attachment_file_type_key_name = "fileType"
        # self._get_chat_members_url = (
        #     "https://graph.microsoft.com/v1.0/chats/{conversation_id}/members"
        # )
        # self._get_chat_members_request_data_key_name = "value"
        # self._get_chat_member_id_key_name = "id"
        # self._get_chat_member_user_id_key_name = "userId"
        # self._get_chat_member_email_key_name = "email"
        # self._get_chat_member_name_key_name = "displayName"
        # self._get_chat_member_role_key_name = "roles"
        # self._consent_card_response_value_key_name = "value"
        # self._consent_card_response_type_key_name = "type"
        # self._consent_card_response_type_value = "fileUpload"
        # self._consent_card_response_action_key_name = "action"
        # self._consent_card_response_action_accept = "accept"
        # self._consent_card_response_action_decline = "decline"
        # self._consent_card_response_upload_info_key_name = "uploadInfo"
        # self._consent_card_response_upload_url_key_name = "uploadUrl"
        # self._consent_card_response_content_url_key_name = "contentUrl"
        # self._consent_card_response_file_name_key_name = "name"
        # self._consent_card_response_file_type_key_name = "fileType"
        # self._consent_card_response_unique_id_key_name = "uniqueId"
        # self._consent_card_response_context_key_name = "context"
        # self._consent_card_response_context_file_object_name_key_name = (
        #     "file_object_name"
        # )
        # self._ms_teams_data_conversation_key_name = "conversation"
        # self._ms_teams_data_conversation_id_key_name = "id"
        # self._file_upload_failed_message = "File {file_name} upload failed"
        # self._file_upload_declined_message = "Declined. We won't upload file."
        # self._file_upload_complete_message = (
        #     "File uploaded. Your file {file_name} is ready to download."
        # )

    async def send_message(
        self,
        conversation_id: str,
        text: str,
        client_app_id: str,
        client_secret: str,
        tenant_id: str,
    ) -> None:
        async def callback(turn_context: TurnContext) -> None:
            await turn_context.send_activity(text)

        ms_teams_config = MsTeamsSenderConfig(
            client_app_id=client_app_id,
            client_secret=client_secret,
            tenant_id=tenant_id,
        )

        bot_adapter = await self._get_bot_adapter(ms_teams_config=ms_teams_config)

        try:
            await bot_adapter.continue_conversation(
                reference=ConversationReference(
                    conversation=ConversationAccount(
                        id=conversation_id,
                    ),
                    bot=ChannelAccount(id=client_app_id),
                    service_url=self._service_url.format(
                        tenant_id=tenant_id,
                    ),
                ),
                callback=callback,
                bot_id=client_app_id,
            )
        except Exception as exc:
            print(
                f"Error while sending message: {process_exception(exc)}",
            )
            raise exc

    def run_clear_ms_teams_bot_adapter_data(self) -> None:
        if self.is_running_clear_task is True:
            return
        self.is_running_clear_task = True

        clear_task = create_task(self._run_clear_ms_teams_bot_adapter_data())
        clear_task.add_done_callback(self._handler_async_task_result)

    async def _run_clear_ms_teams_bot_adapter_data(self) -> None:
        while True:
            await async_sleep(self._bot_adapter_expiration_limit_seconds)
            await self._clear_ms_teams_bot_adapter_data()

    async def _clear_ms_teams_bot_adapter_data(self) -> None:
        for (
            ms_teams_config,
            bot_adapter_data,
        ) in self._ms_teams_bot_adapter_data.items():
            if self._is_bot_adapter_data_expired(
                bot_adapter_data=bot_adapter_data,
            ):
                self._ms_teams_bot_adapter_data.pop(ms_teams_config)

    async def _get_bot_adapter(
        self, ms_teams_config: MsTeamsSenderConfig
    ) -> BotFrameworkAdapter:
        bot_adapter_data = self._ms_teams_bot_adapter_data.get(ms_teams_config)
        if bot_adapter_data is None:
            return (
                await self._update_bot_adapter(ms_teams_config=ms_teams_config)
            ).bot_adapter

        if self._is_bot_adapter_data_expired(bot_adapter_data=bot_adapter_data):
            return (
                await self._update_bot_adapter(
                    ms_teams_config=ms_teams_config,
                )
            ).bot_adapter

        return bot_adapter_data.bot_adapter

    def _is_bot_adapter_data_expired(
        self,
        bot_adapter_data: MsTeamsBotFrameworkAdapterData,
    ) -> bool:
        bot_adapter_data_expiration_seconds = (
            bot_adapter_data.exp - datetime.now(tz=ZoneInfo("UTC")).timestamp()
        )
        return (
            bot_adapter_data_expiration_seconds
            < self._bot_adapter_expiration_limit_seconds
        )

    async def _update_bot_adapter(
        self, ms_teams_config: MsTeamsSenderConfig
    ) -> MsTeamsBotFrameworkAdapterData:
        bot_adapter = MsTeamsBotFrameworkAdapterData(
            bot_adapter=BotFrameworkAdapter(
                settings=BotFrameworkAdapterSettings(
                    app_id=ms_teams_config.client_app_id,
                    app_password=ms_teams_config.client_secret,
                    channel_auth_tenant=ms_teams_config.tenant_id,
                ),
            ),
            exp=int(datetime.now(tz=ZoneInfo("UTC")).timestamp())
            + self._bot_adapter_expiration_seconds,
        )
        self._ms_teams_bot_adapter_data[ms_teams_config] = bot_adapter
        return bot_adapter

    @staticmethod
    def _handler_async_task_result(task: Task) -> None:
        try:
            task.result()
        except Exception as exc:
            print(f"Unhandled exception in async task result: {process_exception(exc)}")


ms_teams_sender = MsTeamsSender()
