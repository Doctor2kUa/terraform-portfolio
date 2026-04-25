import asyncio  # noqa
import base64
import os
import pathlib

import pytest  # noqa

from schemas import LLMModels  # noqa
from main import InputDataSchema, main_func

models_test_data = {
    "command": "Answer the best way possible. Your name is {llm_name} - say it",
    "role_description": "You are a cashier",
    "variables": {
        "llm_name": "Dummy LLM",
        "name": "Dmitry",
    },
    "chat_history": [
        {"message_type": "human", "content": "Hi!"},
        {"message_type": "ai", "content": "Hi, how can I help you?"},
        {"message_type": "human", "content": "I need a bag of chips and zero cola"},
    ],
    "user_message": "And, by the way, a chewing gum",
    "temperature": 0.7,
    "auth": {
        "openai_api_key": os.environ.get("OPENAI_API_KEY", "<API_KEY>"),
        "anthropic_api_key": os.environ.get("ANTHROPIC_API_KEY", "<API_KEY>"),
        "xai_api_key": os.environ.get("XAI_API_KEY", "<API_KEY>"),
        "google_api_key": os.environ.get("GOOGLE_API_KEY", "<API_KEY>"),
        "deepseek_api_key": os.environ.get("DEEPSEEK_API_KEY", "<API_KEY>"),
        "mistral_api_key": os.environ.get("MISTRAL_API_KEY", "<API_KEY>"),
        "qwen_api_key": os.environ.get("QWEN_API_KEY", "<API_KEY>"),
        "azure_openai_api_key": os.environ.get("AZURE_OPENAI_API_KEY", "<API_KEY>"),
        "azure_endpoint": os.environ.get("AZURE_ENDPOINT", "<API_KEY>"),
        "azure_deployment": os.environ.get("AZURE_DEPLOYMENT", "<API_KEY>"),
        "azure_api_version": os.environ.get("AZURE_API_VERSION", "<API_KEY>"),
    },
}

with open(pathlib.Path(__file__).parent / "data" / "sample.pdf", "rb") as f:
    sample_pdf_bytes = f.read()


async def async_worker(model_name: str):
    data_list_for_test = [
        # base data
        models_test_data,
        # streaming
        {
            **models_test_data,
            "streaming_callback_url": "https://jsonplaceholder.typicode.com/posts",
        },
        # structured output
        {
            **models_test_data,
            "response_structure": {
                "title": "Generated schema for LLM",
                "type": "object",
                "properties": {
                    "response": {
                        "type": "string",
                        "description": "Response from LLM",
                    }
                },
                "required": ["response"],
            },
        },
        # human-like structured output
        {
            **models_test_data,
            "response_structure": {
                "response_to_the_user": "str. Response from LLM. User name is {name}.",
            },
        },
        # structured output with streaming
        {
            **models_test_data,
            "response_structure": {
                "title": "Generated schema for LLM",
                "type": "object",
                "properties": {
                    "response": {
                        "type": "string",
                        "description": "Response from LLM",
                    }
                },
                "required": ["response"],
            },
            "streaming_callback_url": "https://jsonplaceholder.typicode.com/posts",
        },
    ]

    # tested here, other raise image. TODO: debug other models.
    if model_name.startswith(("claude-", "gpt-")):
        data_list_for_test.append(
            # base with image
            {
                **models_test_data,
                "files_base64": [
                    {
                        "extension": "pdf",
                        "file_base64": base64.b64encode(sample_pdf_bytes).decode(
                            "utf-8"
                        ),
                    }
                ],
                "command": "Return what is in the document",
            }
        )

    print(
        f"Starting {model_name}. Running {len(data_list_for_test)} tests with different data"
    )
    for i, data in enumerate(data_list_for_test, 1):
        print(f"Running {i} test with data")
        func_result = await main_func(
            InputDataSchema(
                **{
                    **data,
                    "model_name": model_name,
                }
            )
        )
        assert len(func_result.chat_history) == 5 if not data.get("files_base64") else 6
        print(f"Result {i} from {model_name}: {func_result}")
    print(f"Finished {model_name}")


# @pytest.mark.asyncio
# async def test_gpt_azure():
#     models = [i.value for i in LLMModels if i.name.startswith("GPT_AZURE")]
#     # take only first model for testing
#     models = models[:1]
#     await asyncio.gather(*(async_worker(elem) for elem in models))


# @pytest.mark.asyncio
# async def test_gpt_openai():
#     models = [i.value for i in LLMModels if i.name.startswith("GPT_OPENAI")]
#     # take only first model for testing
#     models = models[:1]
#     await asyncio.gather(*(async_worker(elem) for elem in models))


# @pytest.mark.asyncio
# async def test_claude_anthropic():
#     models = [i.value for i in LLMModels if i.name.startswith("CLAUDE_")]
#     # take only first model for testing
#     models = models[:1]
#     await asyncio.gather(*(async_worker(elem) for elem in models))


# @pytest.mark.asyncio
# async def test_gemini_google():
#     models = [i.value for i in LLMModels if i.name.startswith("GEMINI_")]
#     # take only first model for testing
#     models = models[:1]
#     await asyncio.gather(*(async_worker(elem) for elem in models))


# @pytest.mark.asyncio
# async def test_deepseek():
#     models = [i.value for i in LLMModels if i.name.startswith("DEEPSEEK_")]
#     # take only first model for testing
#     models = models[:1]
#     await asyncio.gather(*(async_worker(elem) for elem in models))


# @pytest.mark.asyncio
# async def test_xai_grok():
#     models = [i.value for i in LLMModels if i.name.startswith("GROK_")]
#     # take only first model for testing
#     models = models[:1]
#     await asyncio.gather(*(async_worker(elem) for elem in models))


@pytest.mark.asyncio
async def test_mistral():
    # models = [i.value for i in LLMModels if i.name.startswith("MISTRAL_")]
    # # take only first model for testing
    # models = models[:1]
    models = ["mistral-large-2411"]
    await asyncio.gather(*(async_worker(elem) for elem in models))


# @pytest.mark.asyncio
# async def test_qwen():
#     models = [i.value for i in LLMModels if i.name.startswith("QWEN_")]
#     # take only first model for testing
#     models = models[:1]
#     await asyncio.gather(*(async_worker(elem) for elem in models))
