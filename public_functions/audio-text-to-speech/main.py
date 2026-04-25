from enum import StrEnum
from typing import Literal

from elevenlabs.client import ElevenLabs
from openai import AsyncOpenAI
from openai._types import NOT_GIVEN
from pydantic import BaseModel, Field
from utils import bytes_to_base64


class TTSModels(StrEnum):
    """OpenAI Text-to-Speech models"""

    OPENAI_GPT_4O_MINI_TTS = "gpt-4o-mini-tts"
    OPENAI_TTS_1 = "tts-1"
    OPENAI_TTS_1_HD = "tts-1-hd"
    # Elevenlabs
    ELEVENLABS_MONOLINGUAL_V1 = "elevenlabs_eleven_monolingual_v1"
    ELEVENLABS_MULTILINGUAL_V2 = "eleven_multilingual_v2"
    ELEVENLABS_MULTILINGUAL_STS_V2 = "eleven_multilingual_sts_v2"
    ELEVENLABS_ENGLISH_STS_V2 = "eleven_english_sts_v2"
    ELEVENLABS_FLASH_V2_5 = "eleven_flash_v2_5"
    ELEVENLABS_TURBO_V2_5 = "eleven_turbo_v2_5"
    ELEVENLABS_TURBO_V2 = "eleven_turbo_v2"
    ELEVENLABS_FLASH_V2 = "eleven_flash_v2"


class TTSVoices(StrEnum):
    # OpenAI
    OPENAI_ALLOY = "openai_alloy"
    OPENAI_ASH = "openai_ash"
    OPENAI_CORAL = "openai_coral"
    OPENAI_ECHO = "openai_echo"
    OPENAI_FABLE = "openai_fable"
    OPENAI_ONYX = "openai_onyx"
    OPENAI_NOVA = "openai_nova"
    OPENAI_SAGE = "openai_sage"
    OPENAI_SHIMMER = "openai_shimmer"


class TTSService(StrEnum):
    ELEVENLABS = "ElevenLabs"
    OPENAI = "OpenAI"


class AuthSettings(BaseModel):
    openai_api_key: str | None = None
    elevenlabs_api_key: str | None = None


class InputDataSchema(BaseModel):
    text: str = Field(..., description="Text to convert")
    model: TTSModels = Field(
        TTSModels.OPENAI_GPT_4O_MINI_TTS,
        description="Text-to-speech model",
    )
    voice: TTSVoices | str = Field(
        TTSVoices.OPENAI_ONYX,
        description="Text-to-speech voice. For OpenAI - from selections. For E8s - voice name in string format",
    )
    service: TTSService = Field(
        TTSService.OPENAI, description="Service name. not required"
    )
    speed: float | None = Field(
        None,
        description="Audio speed",
    )
    prompt: str | None = Field(
        None,
        description=(
            "Text-to-speech prompt for additional instructions. Ex: angry voice. Available only for OpenAI models"
        ),
    )
    auth: AuthSettings = Field(..., description="Authentication settings")
    extension: Literal["mp3", "opus", "aac", "flac", "wav", "pcm"] = Field(
        "mp3",
        description="Audio format",
    )


class OutputDataSchema(BaseModel):
    audio_name: str = Field("audio.mp3", description="Name of the audio file")
    audio_base64: str = Field(..., description="Base64 encoded audio file")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Convert text to speech audio"""
    audio_base64 = ""
    if data.service == TTSService.OPENAI:
        voice = data.voice.split("_")[-1]
        client = AsyncOpenAI(api_key=data.auth.openai_api_key)
        instructions_allowed_models = [TTSModels.OPENAI_GPT_4O_MINI_TTS]
        if data.prompt is not None and data.model not in instructions_allowed_models:
            raise ValueError(
                f"The instruction for this model {data.model} is not allowed"
            )

        response = await client.audio.speech.create(
            model=data.model,
            voice=voice,
            input=data.text,
            instructions=data.prompt or NOT_GIVEN,
            speed=data.speed or NOT_GIVEN,
        )
        audio_base64 = bytes_to_base64(response.content)
    elif data.service == TTSService.ELEVENLABS:
        allowed_output_formats_detailed = [
            "mp3_44100_128",
            "mp3_22050_32",
            "mp3_44100_32",
            "mp3_44100_64",
            "mp3_44100_96",
            "mp3_44100_192",
            "pcm_8000",
            "pcm_16000",
            "pcm_22050",
            "pcm_24000",
            "pcm_44100",
            "pcm_48000",
            "ulaw_8000",
            "alaw_8000",
            "opus_48000_32",
            "opus_48000_64",
            "opus_48000_96",
            "opus_48000_128",
            "opus_48000_192",
        ]
        allowed_output_formats = list(
            {format_.split("_")[0] for format_ in allowed_output_formats_detailed}
        )
        output_format = next(
            (
                format_
                for format_ in allowed_output_formats_detailed
                if format_.startswith(data.extension)
            ),
            None,
        )

        if data.extension not in allowed_output_formats:
            raise ValueError(
                f"Extension {data.extension} not allowed. Allowed extensions: {allowed_output_formats}"
            )
        elif 1.2 < data.speed < 0.7:
            raise ValueError("Speed must be between 0.7 and 1.2")

        client = ElevenLabs(api_key=data.auth.elevenlabs_api_key)
        voices = client.voices.search(include_total_count=True)
        voice_id = next(
            (voice.voice_id for voice in voices.voices if voice.name == data.voice),
            None,
        )

        if voice_id is None:
            raise ValueError(f"Voice {data.voice} not found")

        audio = client.text_to_speech.convert(
            text=data.text,
            voice_id=voice_id,
            model_id=data.model,
            output_format=output_format,
            voice_settings={
                "stability": 0.5,
                "similarity_boost": 0.8,
                "style": 0.0,
                "use_speaker_boost": True,
                "speed": data.speed,
            },
        )
        audio_base64 = bytes_to_base64(b"".join(audio))
    else:
        raise ValueError(f"Service {data.service} not supported")

    return OutputDataSchema(
        audio_name=f"audio.{data.extension}", audio_base64=audio_base64
    )


if __name__ == "__main__":
    import json
    import asyncio

    data = {
        "text": "Hello world!",
        "auth": {
            "openai_api_key": "key",
            "elevenlabs_api_key": None,
        },
        "model": "gpt-4o-mini-tts",
        "voice": "openai_onyx",
        "service": "OpenAI",
        "speed": 1.1,
        "extension": "mp3",
        "prompt": "Angry voice",
    }

    print(json.dumps(InputDataSchema(**data).model_dump(), indent=4))

    res = asyncio.run(main_func(InputDataSchema(**data)))
    print(res)
