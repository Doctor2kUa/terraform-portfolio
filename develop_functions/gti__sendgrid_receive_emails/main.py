from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    integration_url: str = Field(..., description="Integration url to domain")
    token: str = Field(..., description="Token for authentication")
    login: str = Field(..., description="Login for authentication")


class OutputDataSchema(BaseModel):
    was_set: bool = Field(..., description="was webhook set?")
    error: str | None = Field(None, description="Error message if any")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """
    Set a webhook to receive emails via sendgrip-mail integration
    You should use this function if you want to receive the emails from the outer world.
    Via this function you set the webhook to sendgrid intergation.
    """
    try:
        request_url_base = data.integration_url
        if not request_url_base.endswith("/"):
            request_url_base += "/"
        request_url = request_url_base + "connect_account"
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
        return OutputDataSchema(was_set=False, error=f"Error in data: {e}")
    return OutputDataSchema(was_set=True)
