import os

from _system.schemas import FunctionTestCasesDataSchema

TEST_CASES = [
    FunctionTestCasesDataSchema(
        title="Transcribe Audio File with GPT-4o",
        description="Transcribe a short English audio clip using the GPT-4o speech-to-text model and check if it can correctly detect 'hello world' in the response.",
        args_data={
            "audio_name": "audio.mp3",
            "audio_data": "SUQzBAAAAAAAI1RT...VVVVVVVVVVVVVVV",
            "model": "gpt-4o-transcribe",
            "language": "eng",
            "prompt": "User talks in english",
            "auth": {
                "openai_api_key": os.environ.get("OPENAI_API_KEY", "<API_KEY>"),
            },
        },
        returns_data={"response": "hello world..."},
    )
]
