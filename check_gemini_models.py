
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mainpro.settings")
django.setup()

from ai_engine.gemini_client import client
from google.genai import types

print("Testing Gemini speech generation...")

response = client.models.generate_content(
    model="gemini-3.8-flash-tts",
    contents="Bonjour ! Comment ça va aujourd'hui ?",
    config=types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(
                    voice_name="Kore"
                )
            )
        )
    )
)

audio_saved = False

for part in response.parts:
    if part.inline_data and part.inline_data.data:
        with open("test_tts.wav", "wb") as audio_file:
            audio_file.write(part.inline_data.data)

        audio_saved = True
        print("Success! Audio saved as test_tts.wav")
        break

if not audio_saved:
    print("No audio was returned. Check the model response.")
