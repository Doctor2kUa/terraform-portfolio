from typing import Any

import httpx
from http_request_managers.httpx_clients_manager import HTTPXClientsManager
from http_request_managers.httpx_manager_settings import HTTPX_MANAGER_SETTINGS
from http_request_managers.httpx_manager_setup import HTTPXManager
from http_request_managers.utils.date_time_utils_base import DateTimeUtils
from http_request_managers.utils.http_info import HTTPMethod
from httpx._client import UseClientDefault
from httpx._types import (
    CookieTypes,
    HeaderTypes,
    QueryParamTypes,
    RequestContent,
    RequestData,
    RequestExtensions,
    RequestFiles,
    TimeoutTypes,
)


class MyHTTPXManager(HTTPXManager):
    def _get_request_kwargs(
        self,
        *,
        method: HTTPMethod,
        url: str,
        content: RequestContent | None = None,
        data: RequestData | None = None,
        data_for_json: dict[str, Any] | list[Any] | None = None,
        files: RequestFiles | None = None,
        params: QueryParamTypes | None = None,
        headers: HeaderTypes | None = None,
        cookies: CookieTypes | None = None,
        follow_redirects: bool | UseClientDefault | None = None,
        timeout: TimeoutTypes | UseClientDefault | None = None,
        extensions: RequestExtensions | None = None,
        auth: tuple[str, str] | None = None,
    ) -> dict[str, Any]:
        request_kwargs: dict[str, Any] = {"url": url, "method": method.value}
        if params:
            request_kwargs["params"] = params
        if headers:
            request_kwargs["headers"] = headers
        if cookies:
            request_kwargs["cookies"] = cookies
        if auth:
            request_kwargs["auth"] = auth
        if follow_redirects:
            request_kwargs["follow_redirects"] = follow_redirects
        if timeout:
            request_kwargs["timeout"] = timeout
        if extensions:
            request_kwargs["extensions"] = extensions
        if content:
            request_kwargs["content"] = content
        if data:
            request_kwargs["data"] = data
        if files:
            request_kwargs["files"] = files
        if data_for_json:
            request_kwargs["json"] = data_for_json
        return request_kwargs

    async def _run_async_request(
        self,
        method: HTTPMethod,
        request_kwargs: dict[str, Any],
        url: str,
    ) -> httpx.Response:
        httpx_cl_data = await self._httpx_clients_manager.get_httpx_client_data()

        try:
            response = await httpx_cl_data.client.request(**request_kwargs)
        finally:
            await self._httpx_clients_manager.put_httpx_client_data(httpx_cl_data)
        return response


date_time_utils = DateTimeUtils(app_time_zone="UTC")
my_httpx_manager = MyHTTPXManager(
    httpx_clients_manager=HTTPXClientsManager(
        pool_min_size=HTTPX_MANAGER_SETTINGS.POOL_MIN_SIZE,
        pool_max_size=HTTPX_MANAGER_SETTINGS.POOL_MAX_SIZE,
        client_request_count_limit=HTTPX_MANAGER_SETTINGS.CLIENT_REQUEST_COUNT_LIMIT,
        client_expire_time_sec=HTTPX_MANAGER_SETTINGS.CLIENT_EXPIRE_TIME_SECONDS,
        date_time_utils=date_time_utils,
    ),
)
