from google.genai import types

from .gemini_client import client
from .models import Conversation, ConversationMessage
from .prompts import build_language_system_instruction


def chat(
    message,
    history,
    learning_language,
    level,
    stage
):
    system_instruction = build_language_system_instruction(
        learning_language=learning_language,
        level=level,
        stage=stage
    )

    contents = []

    for item in history:
        contents.append(
            types.Content(
                role=item["role"],
                parts=[
                    types.Part.from_text(
                        text=item["text"]
                    )
                ]
            )
        )

    contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(
                    text=message
                )
            ]
        )
    )

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction
        )
    )

    ai_response = response.text

    updated_history = history.copy()

    updated_history.append({
        "role": "user",
        "text": message
    })

    updated_history.append({
        "role": "model",
        "text": ai_response
    })

    return ai_response, updated_history


def get_conversation_history(conversation):
    messages = conversation.messages.all()

    history = []

    for message in messages:
        history.append({
            "role": message.role,
            "text": message.message
        })

    return history


def chat_with_conversation(
    conversation,
    message
):
    history = get_conversation_history(
        conversation
    )

    ai_response, updated_history = chat(
        message=message,
        history=history,
        learning_language=conversation.learning_language,
        level=conversation.level,
        stage=conversation.stage
    )

    ConversationMessage.objects.create(
        conversation=conversation,
        role="user",
        message=message
    )

    ConversationMessage.objects.create(
        conversation=conversation,
        role="model",
        message=ai_response
    )

    return ai_response