import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Text-to-Speech Conversion with ElevenLabs",
        description="Convert a simple English sentence to speech audio using ElevenLabs voice 'Roger' and v2 multilingual model.",
        args_data={
            "text": "Hello world!",
            "auth": {
                "openai_api_key": os.environ.get("OPENAI_API_KEY", "<API_KEY>"),
                "elevenlabs_api_key": os.environ.get("ELEVENLABS_API_KEY", "<API_KEY>"),
            },
            "model": "eleven_multilingual_v2",
            "voice": "Roger",
            "service": "ElevenLabs",
            "speed": 1.1,
            "extension": "mp3",
            "prompt": "Angry voice",
        },
        returns_data={"audio": "<binary_mp3_audio>"},
    )
]
