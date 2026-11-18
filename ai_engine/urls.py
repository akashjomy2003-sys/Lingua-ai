
from django.urls import path
from . import views

urlpatterns = [
    path(
        'chat/',
        views.ai_chat,
        name='ai_chat'
    ),

    path(
        'chat/<int:conversation_id>/',
        views.ai_chat,
        name='ai_chat'
    ),

    path(
        'translate/<int:message_id>/',
        views.translate_message,
        name='translate_message'
    ),

    path(
        'new/',
        views.new_conversation,
        name='new_conversation'
    ),

    # Open speaking practice and create a conversation if needed
    path(
        'speak/',
        views.speak_page,
        name='speak_page'
    ),

    # Open speaking practice for an existing conversation
    path(
        'speak/<int:conversation_id>/',
        views.speak_page,
        name='speak_conversation'
    ),

    # Receive microphone recordings
    path(
        'speak/<int:conversation_id>/audio/',
        views.audio_speak,
        name='audio_speak'
    ),
]
