from google.genai import types

from .gemini_client import client


def translate_text(
    text,
    source_language,
    target_language="English"
):

    prompt = f"""
Translate the following text from {source_language}
to {target_language}.

Return only the translation.
Do not add explanations, notes, quotation marks,
or additional text.

Text:
{text}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.1
        )
    )

    return response.text.strip()