import asyncio

import pytest
from schemas import InputDataSchema, LLMModels
from main import main_func
from tests import TEST_CASES


async def async_worker(model_name: str):
    for i, case in enumerate(TEST_CASES, 1):
        print(f"Running test with data")
        input_data = InputDataSchema(
            **{
                **case.args_data,
                "model_name": model_name,
            }
        )
        func_result = await main_func(input_data)
        assert bool(func_result.response) is not False
        print(f"Result {i} from {model_name}: {func_result}")


@pytest.mark.asyncio
async def test_gpt_openai():
    models = [i.value for i in LLMModels if i.name.startswith("GPT_OPENAI")]
    # take only first model for testing
    models = models[:1]
    await asyncio.gather(*(async_worker(elem) for elem in models))
