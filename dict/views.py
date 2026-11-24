from django.contrib.auth.decorators import login_required
import hashlib
import logging

from django.core.cache import cache
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render

from .models import DictionaryLookup
from .dictionary_service import lookup_word
from .tts_service import synthesize_speech, SUPPORTED_LANGUAGES

logger = logging.getLogger(__name__)


def process_dictionary_lookup(
    user,
    word,
    source_language,
    target_language
):
    result = lookup_word(
        word=word,
        source_language=source_language,
        target_language=target_language
    )

    translation = ""
    meaning = ""
    example_sentence = ""

    # Clean possible markdown formatting from Gemini
    result = result.replace("```text", "").replace("```", "").strip()

    # Split response into sections
    sections = {
        "TRANSLATION:": "translation",
        "MEANING:": "meaning",
        "EXAMPLE:": "example_sentence"
    }

    current_section = None

    for line in result.splitlines():

        line = line.strip()

        if not line:
            continue

        # Check whether this line starts a new section
        matched_section = False

        for marker, field in sections.items():

            if line.upper().startswith(marker):

                current_section = field

                # Get content after the marker if it exists
                content = line[len(marker):].strip()

                if content:
                    if field == "translation":
                        translation = content

                    elif field == "meaning":
                        meaning = content

                    elif field == "example_sentence":
                        example_sentence = content

                matched_section = True
                break

        if matched_section:
            continue

        # If content is on the next line, add it to the current section
        if current_section == "translation":
            if translation:
                translation += " " + line
            else:
                translation = line

        elif current_section == "meaning":
            if meaning:
                meaning += " " + line
            else:
                meaning = line

        elif current_section == "example_sentence":
            if example_sentence:
                example_sentence += " " + line
            else:
                example_sentence = line

    DictionaryLookup.objects.create(
        user=user,
        word=word,
        source_language=source_language,
        target_language=target_language,
        translation=translation,
        meaning=meaning,
        example_sentence=example_sentence
    )

    return {
        "translation": translation,
        "meaning": meaning,
        "example_sentence": example_sentence
    }

@login_required
def dictionary_home(request):

    if request.user.role != "student":
        return render(
            request,
            "dict/dictionary.html",
            {
                "error": "Dictionary is available for students."
            }
        )

    result = None
    word = ""

    source_language = "English"

    target_language = (
        request.user.learning_language
        or "French"
    )

    if request.method == "POST":

        word = request.POST.get(
            "word",
            ""
        ).strip()

        source_language = request.POST.get(
            "source_language",
            source_language
        ).strip()

        target_language = request.POST.get(
            "target_language",
            target_language
        ).strip()

        if word and source_language and target_language:

            if source_language != target_language:

                result = process_dictionary_lookup(
                    user=request.user,
                    word=word,
                    source_language=source_language,
                    target_language=target_language
                )

    history = DictionaryLookup.objects.filter(
        user=request.user
    )[:10]

    return render(
        request,
        "dict/dictionary.html",
        {
            "result": result,
            "word": word,
            "source_language": source_language,
            "target_language": target_language,
            "history": history
        }
    )


@login_required
def dictionary_api(request):

    if request.user.role != "student":
        return JsonResponse(
            {
                "success": False,
                "error": "Dictionary is available for students."
            },
            status=403
        )

    if request.method != "POST":
        return JsonResponse(
            {
                "success": False,
                "error": "POST request required."
            },
            status=405
        )

    word = request.POST.get(
        "word",
        ""
    ).strip()

    source_language = request.POST.get(
        "source_language",
        "English"
    ).strip()

    target_language = request.POST.get(
        "target_language",
        request.user.learning_language or "French"
    ).strip()

    if not word:
        return JsonResponse(
            {
                "success": False,
                "error": "Please enter a word."
            },
            status=400
        )

    if not source_language or not target_language:
        return JsonResponse(
            {
                "success": False,
                "error": "Please select both languages."
            },
            status=400
        )

    if source_language == target_language:
        return JsonResponse(
            {
                "success": False,
                "error": "Source and target languages must be different."
            },
            status=400
        )

    try:

        result = process_dictionary_lookup(
            user=request.user,
            word=word,
            source_language=source_language,
            target_language=target_language
        )

        return JsonResponse(
            {
                "success": True,
                "word": word,
                "source_language": source_language,
                "target_language": target_language,
                "translation": result["translation"],
                "meaning": result["meaning"],
                "example_sentence": result["example_sentence"]
            }
        )

    except Exception as error:

        print(
            "Dictionary API error:",
            error
        )

        return JsonResponse(
            {
                "success": False,
                "error": "Unable to look up this word right now."
            },
            status=500
        )


@login_required
def dictionary_tts(request):
    """Return spoken audio (WAV) for a piece of text in the given language."""

    if request.user.role != "student":
        return JsonResponse(
            {"error": "Dictionary is available for students."},
            status=403
        )

    text = request.GET.get("text", "").strip()
    language = request.GET.get("language", "").strip()

    if not text:
        return JsonResponse({"error": "No text provided."}, status=400)

    if language not in SUPPORTED_LANGUAGES:
        return JsonResponse({"error": "Unsupported language."}, status=400)

    text = text[:400]

    cache_key = "dicttts2:" + hashlib.sha256(
        f"{language}|{text}".encode("utf-8")
    ).hexdigest()

    audio = cache.get(cache_key)

    if audio is None:
        try:
            audio = synthesize_speech(text, language)
        except Exception:
            logger.exception("Dictionary TTS failed")
            return JsonResponse(
                {"error": "Unable to generate audio right now."},
                status=502
            )
        cache.set(cache_key, audio, 60 * 60 * 24)

    response = HttpResponse(audio, content_type="audio/wav")
    response["Cache-Control"] = "private, max-age=86400"
    return response