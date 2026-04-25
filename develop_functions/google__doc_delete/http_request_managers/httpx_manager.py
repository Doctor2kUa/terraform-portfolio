from typing import Any

import httpx
from http_request_managers.httpx_clients_manager import HTTPXClientsManager
from http_request_managers.httpx_manager_settings import HTTPX_MANAGER_SETTINGS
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


# ruff: noqa: PLR0913
class HTTPXManager:
    def __init__(
        self,
        httpx_clients_manager: HTTPXClientsManager,
    ) -> None:
        self._methods_simple = frozenset(
            {
                HTTPMethod.GET,
                HTTPMethod.DELETE,
            },
        )
        self._httpx_clients_manager = httpx_clients_manager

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
        request_kwargs: dict[str, Any] = {"url": url}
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

        if method in self._methods_simple:
            return request_kwargs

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
            method_map = {
                HTTPMethod.GET: httpx_cl_data.client.get,
                HTTPMethod.POST: httpx_cl_data.client.post,
                HTTPMethod.PUT: httpx_cl_data.client.put,
                HTTPMethod.PATCH: httpx_cl_data.client.patch,
                HTTPMethod.DELETE: httpx_cl_data.client.delete,
            }

            client_method = method_map.get(method)
            if not client_method:
                # loguru_logger.error(f"Unknown method: {method}")
                raise ValueError(f"Unknown method: {method}")

            response = await client_method(**request_kwargs)
        except Exception:
            #             loguru_logger.error(
            #                 f"Error while request to {url} with method {method}: {e!r}",
            #             )
            raise
        finally:
            await self._httpx_clients_manager.put_httpx_client_data(httpx_cl_data)
        return response

    async def async_request(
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
        timeout: (
            TimeoutTypes | UseClientDefault | None
        ) = HTTPX_MANAGER_SETTINGS.TIMEOUT,
        extensions: RequestExtensions | None = None,
        login: str | None = None,
        password: str | None = None,
    ) -> httpx.Response:
        auth = (login, password) if login and password else None
        request_kwargs = self._get_request_kwargs(
            method=method,
            url=url,
            content=content,
            data=data,
            data_for_json=data_for_json,
            files=files,
            params=params,
            headers=headers,
            cookies=cookies,
            follow_redirects=follow_redirects,
            timeout=timeout,
            extensions=extensions,
            auth=auth,
        )
        return await self._run_async_request(
            request_kwargs=request_kwargs,
            method=method,
            url=url,
        )
