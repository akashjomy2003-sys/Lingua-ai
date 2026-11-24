import io
import wave

from google.genai import types
from ai_engine.gemini_client import client

TTS_MODEL = "gemini-3.8-flash-tts"   # same model used in ai_engine/views.py
TTS_VOICE = "Kore"
SUPPORTED_LANGUAGES = {"English", "French", "German"}


def _to_wav(audio_bytes, mime_type):
    """Return WAV bytes. Gemini may send raw 16-bit PCM (24 kHz, mono)."""
    if audio_bytes[:4] == b"RIFF":
        return audio_bytes

    sample_rate = 24000
    if mime_type and "rate=" in mime_type:
        try:
            sample_rate = int(mime_type.split("rate=")[1].split(";")[0])
        except ValueError:
            pass

    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(audio_bytes)
    return buffer.getvalue()


LANGUAGE_CODES = {
    "English": "en-US",
    "French": "fr-FR",
    "German": "de-DE",
}


def _generate(text, language_code):
    speech_kwargs = {
        "voice_config": types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name=TTS_VOICE
            )
        )
    }
    if language_code:
        speech_kwargs["language_code"] = language_code

    # IMPORTANT: a TTS model speaks EVERYTHING in `contents`, so we send
    # only the text to be spoken. Never add instructions here.
    return client.models.generate_content(
        model=TTS_MODEL,
        contents=text,
        config=types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(**speech_kwargs),
        ),
    )


def synthesize_speech(text, language):
    """Speak `text` in `language` and return WAV bytes."""
    code = LANGUAGE_CODES.get(language)

    try:
        response = _generate(text, code)
    except Exception:
        # If language_code isn't accepted, rely on auto-detection.
        response = _generate(text, None)

    for part in response.parts:
        if part.inline_data and part.inline_data.data:
            return _to_wav(
                part.inline_data.data,
                part.inline_data.mime_type,
            )

    raise RuntimeError("Gemini returned no audio.")