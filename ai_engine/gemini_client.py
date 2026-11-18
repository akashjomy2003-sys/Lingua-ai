from google import genai
from google.genai import types

from django.conf import settings

from .prompts import build_language_system_instruction


client = genai.Client(
    api_key=settings.GEMINI_API_KEY
)


def generate_text(prompt):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


def generate_language_response(
    message,
    learning_language,
    level,
    stage
):
    system_instruction = build_language_system_instruction(
        learning_language=learning_language,
        level=level,
        stage=stage
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=message,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction
        )
    )

    return response.text