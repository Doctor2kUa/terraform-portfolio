import base64
import io
from enum import StrEnum

from openai import AsyncOpenAI
from openai._types import NOT_GIVEN
from pydantic import BaseModel, Field

STT_SUPPORTED_FORMATS = ["mp3", "mp4", "mpeg", "mpga", "m4a", "wav", "webm"]


class STTModels(StrEnum):
    """OpenAI Speech-to-Text models"""

    GPT_4O_TRANSCRIBE = "gpt-4o-transcribe"
    GPT_4O_MINI_TRANSCRIBE = "gpt-4o-mini-transcribe"
    WHISPER = "whisper-1"


class AuthSettings(BaseModel):
    openai_api_key: str | None = None


class InputDataSchema(BaseModel):
    audio_name: str = Field(
        ..., description=f"Audio name with extension, ex: audio.mp3"
    )
    audio_data: str = Field(
        ...,
        description=f"Audio data in base64 format. Supported formats: {STT_SUPPORTED_FORMATS}",
    )
    model: STTModels = Field(STTModels.GPT_4O_TRANSCRIBE, description="Model for stt")
    language: str | None = Field(
        None,
        description="Language of the audio. Available languages: https://en.wikipedia.org/wiki/List_of_ISO_639-1_codes",
    )
    prompt: str | None = Field(
        None,
        description="Prompt for the transcription. Add here your peculiar instructions",
    )
    auth: AuthSettings = Field(..., description="Authentication settings")


class OutputDataSchema(BaseModel):
    response: str = Field(..., description="The transcript of the audio")


async def main_func(
    data: InputDataSchema,
) -> OutputDataSchema:
    """Transcribe audio into text"""
    audio_buffer = io.BytesIO(base64.b64decode(data.audio_data))
    openai_client = AsyncOpenAI(
        api_key=data.auth.openai_api_key,
    )
    language = data.language or NOT_GIVEN
    prompt = data.prompt or NOT_GIVEN

    # In order for the Whisper API to work, the buffer with the audio-bytes has to have a name
    audio_buffer.name = data.audio_name
    transcription = await openai_client.audio.transcriptions.create(
        model=data.model,
        file=audio_buffer,
        language=language,
        prompt=prompt,
        temperature=0,
    )
    return OutputDataSchema(response=transcription.text)
