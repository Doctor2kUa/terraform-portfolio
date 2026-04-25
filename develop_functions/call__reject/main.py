import json

from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from pydantic import BaseModel


class InputDataSchema(BaseModel):
    integration_url: str
    chat_id: str
    client_sid: str


class OutputDataSchema(BaseModel):
    success: bool
    error: str | None = None


if __name__ == "__main__":
    with open("input_schema.json", "w") as f:
        f.write(json.dumps(InputDataSchema.model_json_schema()))
    with open("output_schema.json", "w") as f:
        f.write(json.dumps(OutputDataSchema.model_json_schema()))


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    try:
        print(f"Received call__reject request: {data}")
        request_url_base = data.integration_url
        if not request_url_base.endswith("/"):
            request_url_base += "/"
        request_url = request_url_base + "reject_call"
        request_data = {"chat_id": data.chat_id, "client_sid": data.client_sid}

        response = await httpx_manager.async_request(
            method=HTTPMethod.POST,
            url=request_url,
            data_for_json=request_data,
            headers={"Content-Type": "application/json"},
        )
        response.raise_for_status()
    except Exception:
        print("Error occured in call__reject")
        return OutputDataSchema(success=False, error=f"{request_data}")
    return OutputDataSchema(success=True)
