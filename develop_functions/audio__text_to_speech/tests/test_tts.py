import os

import pytest
from main import InputDataSchema, main_func

models_test_data = {
    "text": "Hello world!",
    "auth": {
        "openai_api_key": os.environ.get("OPENAI_API_KEY", "<API_KEY>"),
        "elevenlabs_api_key": os.environ.get("ELEVENLABS_API_KEY", "<API_KEY>"),
    },
    "speed": 1.1,
    "extension": "mp3",
}


# @pytest.mark.asyncio
# async def test_tts_openai():
#     await main_func(InputDataSchema(**{
#         **models_test_data,
#         "model": "gpt-4o-mini-tts",
#         "voice": "openai_alloy",
#         "service": "OpenAI",
#         "prompt": "Angry voice",
#     }))


@pytest.mark.asyncio
async def test_tts_elevenlabs():
    await main_func(
        InputDataSchema(
            **{
                **models_test_data,
                "model": "eleven_multilingual_v2",
                "voice": "Roger",
                "service": "ElevenLabs",
                "prompt": "Angry voice",
            }
        )
    )
