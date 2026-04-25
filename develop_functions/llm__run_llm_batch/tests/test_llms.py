import asyncio

import pytest
from main import InputDataSchema, main_func
from llm_app.schemas import LLMModels
from tests import TEST_CASES


async def async_worker(model_name: str):
    print(f"Starting {model_name}. Running {len(TEST_CASES)} tests with different data")
    for i in TEST_CASES:
        res = await main_func(
            InputDataSchema(**{**i.model_dump(), "model_name": model_name})
        )
    print(f"Finished {model_name}")


# @pytest.mark.asyncio
# async def test_gpt_azure():
#     models = [i.value for i in LLMModels if i.name.startswith("GPT_AZURE")]
#     # take only first model for testing
#     models = models[:1]
#     await asyncio.gather(*(async_worker(elem) for elem in models))


@pytest.mark.asyncio
async def test_gpt_openai():
    models = [i.value for i in LLMModels if i.name.startswith("GPT_OPENAI")]
    # take only first model for testing
    models = models[:1]
    await asyncio.gather(*(async_worker(elem) for elem in models))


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
