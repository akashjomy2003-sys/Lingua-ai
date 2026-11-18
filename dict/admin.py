from django.contrib import admin
from .models import DictionaryLookup


@admin.register(DictionaryLookup)
class DictionaryLookupAdmin(admin.ModelAdmin):

    list_display = (
    'word',
    'source_language',
    'target_language',
    'translation',
    'user',
    'created_at'
    )

    list_filter = (
    'source_language',
    'target_language',
    'created_at'
    )

    search_fields = (
        'word',
        'translation',
        'meaning',
        'user__username',
    )

    ordering = (
        '-created_at',
    )