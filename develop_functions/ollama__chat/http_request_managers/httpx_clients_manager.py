from asyncio import Queue, QueueEmpty, QueueFull
from contextlib import suppress
from dataclasses import dataclass

from http_request_managers.utils.date_time_utils_base import DateTimeUtils
from httpx import AsyncClient


@dataclass
class HTTPXClientsData:
    client: AsyncClient
    request_count: int
    created_at: int


class HTTPXClientsManager:
    def __init__(
        self,
        pool_min_size: int,
        pool_max_size: int,
        client_request_count_limit: int,
        client_expire_time_sec: int,
        date_time_utils: DateTimeUtils,
    ) -> None:
        self._httpx_clients_queue: Queue[HTTPXClientsData] = Queue(pool_max_size)
        self._pool_min_size = pool_min_size
        self._client_request_count_limit = client_request_count_limit
        self._client_expire_time_sec = client_expire_time_sec
        self._date_time_utils = date_time_utils

    async def get_httpx_client_data(self) -> HTTPXClientsData:
        try:
            return self._httpx_clients_queue.get_nowait()
        except QueueEmpty:
            for _ in range(self._pool_min_size):
                try:
                    self._httpx_clients_queue.put_nowait(self._create_new_client_data())
                except QueueFull:
                    break
            return await self._httpx_clients_queue.get()

    async def put_httpx_client_data(
        self,
        httpx_client_data: HTTPXClientsData,
    ) -> None:
        httpx_client_data.request_count += 1
        if httpx_client_data.request_count >= self._client_request_count_limit or (
            self._date_time_utils.get_date_time_now_timestamp()
            - httpx_client_data.created_at
            > self._client_expire_time_sec
        ):
            with suppress(QueueFull):
                await httpx_client_data.client.aclose()
                self._httpx_clients_queue.put_nowait(self._create_new_client_data())
        else:
            try:
                self._httpx_clients_queue.put_nowait(httpx_client_data)
            except QueueFull:
                with suppress(QueueFull):
                    await httpx_client_data.client.aclose()

    def _create_new_client_data(self) -> HTTPXClientsData:
        return HTTPXClientsData(
            client=AsyncClient(),
            request_count=0,
            created_at=self._date_time_utils.get_date_time_now_timestamp(),
        )
