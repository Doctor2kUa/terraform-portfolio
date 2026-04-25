import base64
from enum import StrEnum
from typing import Literal, TypeAlias

from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from langchain_community.utilities.dalle_image_generator import DallEAPIWrapper
from pydantic import BaseModel, Field

ChatHistoryMessageType: TypeAlias = Literal["human", "ai", "system"]


class ImageGenModels(StrEnum):
    DEFAULT = "gpt-image-1"
    GPT_IMAGE = "gpt-image-1"
    DALL_E_2 = "dall-e-2"
    DALL_E_3 = "dall-e-3"

    @classmethod
    def get_key(cls, value: str) -> str:
        for k, v in cls.__members__.items():
            if v == value:
                return k
        raise ValueError(f"No key found for value: {value}")


class AuthSettings(BaseModel):
    openai_api_key: str | None = None


class InputDataSchema(BaseModel):
    command: str = Field(..., description="The command to run")
    model_name: ImageGenModels = Field(
        ImageGenModels.DEFAULT, description="Name of the Img Gen model to use"
    )
    images_number: int = Field(1, description="Number of images to generate")
    auth: AuthSettings = Field(..., description="Authentication settings")


class OutputDataSchema(BaseModel):
    files_base64: list[str] = Field(
        ..., description="List of base64-encoded images in .png format"
    )


def _count_run_llm_exceptions(
    trial_counter: int, max_requests_trials: int, e: Exception
) -> int:
    trial_counter += 1
    if trial_counter >= max_requests_trials:
        print(f"Error invoking LLM: {e}")
        raise Exception(f"Error invoking LLM: {e}") from e
    return trial_counter


async def main_func(data: InputDataSchema) -> OutputDataSchema:
    """Generate image with LLM"""
    images_num = data.images_number
    model_name = data.model_name
    if model_name == ImageGenModels.DALL_E_3 and images_num > 1:
        raise ValueError(
            "DALL_E_3 model allows only 1 image generation for now (30.09.2024). Set images_number to 1",
        )

    images_urls_str = DallEAPIWrapper(  # type: ignore[call-arg]
        n=images_num,
        model=model_name,
        api_key=data.auth.openai_api_key,
    ).run(data.command)
    images_urls = images_urls_str.split("\n")
    images_urls = [
        "https://oaidalleapiprodscus.blob.core.windows.net/private/org-XImxaKCK6SRbWPy7pkAy0Vsx/user-APtEVsRJa1TVrcDqav2hd7uy/img-mDLu4JAbJWCXA7M11ohxPM3n.png?st=2025-05-08T05%3A06%3A05Z&se=2025-05-08T07%3A06%3A05Z&sp=r&sv=2024-08-04&sr=b&rscd=inline&rsct=image/png&skoid=cc612491-d948-4d2e-9821-2683df3719f5&sktid=a48cca56-e6da-484e-a814-9c849652bcb3&skt=2025-05-07T22%3A42%3A46Z&ske=2025-05-08T22%3A42%3A46Z&sks=b&skv=2024-08-04&sig=7sy8zSLM0eXQ8yBd8cZDUzYPMwOaj3NpsC2lNtANBZ0%3D"
    ]

    images_downloaded = [
        (await httpx_manager.async_request(url=url, method=HTTPMethod.GET)).content
        for url in images_urls
    ]
    images_base64 = [base64.b64encode(img).decode("utf-8") for img in images_downloaded]

    return OutputDataSchema(files_base64=images_base64)
