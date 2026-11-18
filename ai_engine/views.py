
import base64
import logging

from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404

from google.genai import types

from .models import Conversation, ConversationMessage
from .conversation_service import chat_with_conversation
from .translation_service import translate_text
from .gemini_client import client


logger = logging.getLogger(__name__)

SUPPORTED_LANGUAGES = {"English", "French", "German"}
SUPPORTED_LEVELS = {"A1", "A2", "B1", "B2"}


def get_student_conversation(request, conversation_id):
    return get_object_or_404(
        Conversation,
        id=conversation_id,
        user=request.user
    )


@login_required
def ai_chat(request, conversation_id=None):
    if request.user.role != "student":
        return redirect("mentor_home")

    if conversation_id:
        conversation = get_student_conversation(
            request, conversation_id
        )
    else:
        learning_language = (
            request.user.learning_language or "French"
        )
        level = request.user.learning_level or "A1"

        conversation = Conversation.objects.create(
            user=request.user,
            learning_language=learning_language,
            level=level,
            stage="Greetings and Introductions",
            title=f"{learning_language} Practice"
        )

    if request.method == "POST":
        message = request.POST.get("message", "").strip()

        if message:
            chat_with_conversation(conversation, message)

        return redirect(
            "ai_chat",
            conversation_id=conversation.id
        )

    messages = conversation.messages.all()

    return render(
        request,
        "ai_engine/chat.html",
        {
            "conversation": conversation,
            "messages": messages,
        }
    )


@login_required
def translate_message(request, message_id):
    if request.user.role != "student":
        return JsonResponse(
            {"error": "Unauthorized"},
            status=403
        )

    if request.method != "POST":
        return JsonResponse(
            {"error": "POST request required"},
            status=400
        )

    message = get_object_or_404(
        ConversationMessage,
        id=message_id,
        conversation__user=request.user
    )

    # Existing text-chat translations default to English.
    # Speaking-page requests can choose both languages.
    source_language = request.POST.get(
        "source_language", ""
    ).strip()

    target_language = request.POST.get(
        "target_language", ""
    ).strip()

    if source_language not in SUPPORTED_LANGUAGES:
        source_language = message.conversation.learning_language

    if target_language not in SUPPORTED_LANGUAGES:
        target_language = "English"

    try:
        translation = translate_text(
            text=message.message,
            source_language=source_language,
            target_language=target_language
        )

        return JsonResponse({
            "translation": translation,
            "source_language": source_language,
            "target_language": target_language
        })

    except Exception:
        logger.exception("Message translation failed")

        return JsonResponse(
            {"error": "Translation failed. Please try again."},
            status=500
        )


@login_required
def new_conversation(request):
    if request.user.role != "student":
        return redirect("mentor_home")

    if request.method == "POST":
        learning_language = request.POST.get(
            "learning_language", ""
        ).strip()

        level = request.POST.get("level", "").strip()

        stage = request.POST.get(
            "stage", "Greetings and Introductions"
        ).strip()

        if learning_language not in SUPPORTED_LANGUAGES:
            learning_language = (
                request.user.learning_language or "French"
            )

        if level not in SUPPORTED_LEVELS:
            level = request.user.learning_level or "A1"

        conversation = Conversation.objects.create(
            user=request.user,
            learning_language=learning_language,
            level=level,
            stage=stage,
            title=f"{learning_language} Practice"
        )

        return redirect(
            "ai_chat",
            conversation_id=conversation.id
        )

    return redirect("ai_chat")


@login_required
def audio_speak(request, conversation_id):
    if request.user.role != "student":
        return JsonResponse(
            {"error": "Unauthorized"},
            status=403
        )

    if request.method != "POST":
        return JsonResponse(
            {"error": "POST request required"},
            status=400
        )

    conversation = get_student_conversation(
        request, conversation_id
    )

    audio_file = request.FILES.get("audio")

    if not audio_file:
        return JsonResponse(
            {"error": "No audio file received."},
            status=400
        )

    # Read the selected settings from the speaking page.
    learning_language = request.POST.get(
        "learning_language",
        conversation.learning_language
    ).strip()

    reply_language = request.POST.get(
        "reply_language", "English"
    ).strip()

    level = request.POST.get(
        "level", conversation.level
    ).strip()

    if learning_language not in SUPPORTED_LANGUAGES:
        return JsonResponse(
            {"error": "Please select a supported practice language."},
            status=400
        )

    if reply_language not in SUPPORTED_LANGUAGES:
        return JsonResponse(
            {"error": "Please select a supported AI reply language."},
            status=400
        )

    if level not in SUPPORTED_LEVELS:
        return JsonResponse(
            {"error": "Please select a supported learning level."},
            status=400
        )

    try:
        audio_bytes = audio_file.read()

        if not audio_bytes:
            return JsonResponse(
                {"error": "The recorded audio is empty."},
                status=400
            )

        # Transcribe speech in the selected practice language.
        transcription_response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=[
                types.Part.from_bytes(
                    data=audio_bytes,
                    mime_type=audio_file.content_type or "audio/webm"
                ),
                (
                    "Transcribe the user's speech accurately. "
                    f"The expected spoken language is {learning_language}. "
                    "Return only the transcription, without explanations. "
                    "Preserve the language actually spoken; do not translate it."
                )
            ]
        )

        user_text = (
            transcription_response.text or ""
        ).strip()

        if not user_text:
            return JsonResponse(
                {
                    "error": (
                        "I could not recognize the speech. "
                        "Please try recording again."
                    )
                },
                status=400
            )

        # Build the conversation history without modifying the text-chat
        # service or its language prompt.
        history = conversation.messages.all()

        contents = []

        for old_message in history:
            contents.append(
                types.Content(
                    role=old_message.role,
                    parts=[
                        types.Part.from_text(
                            text=old_message.message
                        )
                    ]
                )
            )

        contents.append(
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=user_text)
                ]
            )
        )

        speaking_instruction = (
            "You are Lingua AI, a friendly and helpful language tutor. "
            f"The user's practice language is {learning_language}. "
            f"Your reply MUST be written in {reply_language}. "
            f"Use language appropriate for level {level}. "
            "Do not switch to French unless French is the selected reply "
            "language. Do not merely translate the user's sentence. "
            "Respond naturally to what the user said, and ask a relevant "
            "follow-up question when appropriate. "
            "Keep your response concise and suitable for a spoken conversation."
        )

        ai_response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=speaking_instruction
            )
        )

        ai_text = (ai_response.text or "").strip()

        if not ai_text:
            return JsonResponse(
                {"error": "The AI did not generate a text reply."},
                status=502
            )

        # Save both messages using the actual model fields.
        with transaction.atomic():
            ConversationMessage.objects.create(
                conversation=conversation,
                role="user",
                message=user_text
            )

            ai_message = ConversationMessage.objects.create(
                conversation=conversation,
                role="model",
                message=ai_text
            )

        # Generate audio from the same reply text.
        audio_response = client.models.generate_content(
            model="gemini-3.8-flash-tts",
            contents=(
                f"Speak the following text naturally in {reply_language}. "
                "Do not translate or add any extra words.\n\n"
                f"{ai_text}"
            ),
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

        audio_data = None
        audio_mime_type = "audio/wav"

        for part in audio_response.parts:
            if part.inline_data and part.inline_data.data:
                audio_data = part.inline_data.data
                audio_mime_type = (
                    part.inline_data.mime_type or "audio/wav"
                )
                break

        if audio_data is None:
            return JsonResponse(
                {
                    "error": (
                        "The text reply was saved, but audio generation "
                        "did not return audio. Please try again."
                    ),
                    "user_text": user_text,
                    "ai_text": ai_text,
                    "ai_message_id": ai_message.id
                },
                status=502
            )

        return JsonResponse({
            "user_text": user_text,
            "ai_text": ai_text,
            "ai_message_id": ai_message.id,
            "reply_language": reply_language,
            "audio_base64": base64.b64encode(
                audio_data
            ).decode("utf-8"),
            "audio_mime_type": audio_mime_type
        })

    except Exception:
        logger.exception("Audio speaking request failed")

        return JsonResponse(
            {
                "error": (
                    "Speaking failed. Please check the Django terminal "
                    "for the detailed error."
                )
            },
            status=500
        )


@login_required
def speak_page(request, conversation_id=None):
    if request.user.role != "student":
        return redirect("mentor_home")

    if conversation_id:
        conversation = get_student_conversation(
            request, conversation_id
        )
    else:
        learning_language = (
            request.user.learning_language or "French"
        )
        level = request.user.learning_level or "A1"

        conversation = Conversation.objects.create(
            user=request.user,
            learning_language=learning_language,
            level=level,
            stage="Speaking Practice",
            title=f"{learning_language} Speaking Practice"
        )

    return render(
        request,
        "ai_engine/speak.html",
        {"conversation": conversation}
    )
