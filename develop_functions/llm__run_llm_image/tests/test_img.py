import os

import pytest
from main import InputDataSchema, main_func

models_test_data = {
    "command": "Generate image of cat",
    "auth": {
        "openai_api_key": os.environ.get("OPENAI_API_KEY", "<API_KEY>"),
    },
}


@pytest.mark.asyncio
async def test_image_gen():
    await main_func(InputDataSchema(**models_test_data))
