import json
from typing import Any

from http_request_managers.utils.http_info import HTTPMethod
from my_httpx_manager import my_httpx_manager
from pydantic import BaseModel


class InputDataSchema(BaseModel):
    url: str
    model: str
    messages: list | None = None
    tools: list | None = None
    think: bool | None = None
    format: Any | None = None
    "Format can be `json` (str) or a JSON schema (dict)"
    options: dict | None = None
    keep_alive: int | None = None


class OutputDataSchema(BaseModel):
    response: list | None


async def main_func(input_data: InputDataSchema) -> OutputDataSchema:
    try:
        json_params = input_data.model_dump(exclude={"url"}, mode="json")
        json_params["stream"] = False
        result = await my_httpx_manager.async_request(
            url=input_data.url,
            method=HTTPMethod.POST,
            data_for_json=json_params,
            timeout=60,
        )
        if not result.is_success:
            try:
                error_message = result.json()["error"]
                raise Exception(
                    f"Ollama returned an error {result.status_code}: {error_message}"
                )
            except Exception:
                raise Exception(f"Ollama returned an error {result.status_code}")
        else:
            try:
                chunks = result.text.splitlines()
                jsons = [json.loads(c) for c in chunks]
                return OutputDataSchema(response=jsons)
            except Exception:
                raise Exception(
                    f"Ollama returned an invalid application/x-ndjson response:\n{result.text}"
                )
    except Exception as e:
        print(str(e), e)
        raise e
