from google.genai import types
from ai_engine.gemini_client import client


def lookup_word(word, source_language, target_language):
    prompt = f"""
You are a language dictionary assistant.

The user wants to translate the {source_language} word:

{word}

Translate it into {target_language}.

Return the information using exactly this format:

TRANSLATION:
<translation>

MEANING:
<simple meaning in the target language>

EXAMPLE:
<one simple example sentence in {source_language}>

RULES:
- Keep the meaning simple and useful for a language learner.
- If multiple common translations exist, mention the most useful ones.
- The translation must be in {target_language}.
- The meaning must be in {target_language}.
- The example sentence must be in {source_language}.
- Do not add any information outside the requested format.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2
        )
    )

    return response.text.strip()