from django.db import models
from accounts.models import User


class DictionaryLookup(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='dictionary_lookups'
    )

    word = models.CharField(
        max_length=100
    )

    source_language = models.CharField(
    max_length=50,
    null=True,
    blank=True
    )
    target_language = models.CharField(
    max_length=50,
    null=True,
    blank=True
    )

    translation = models.CharField(
        max_length=255
    )

    meaning = models.TextField(
        blank=True
    )

    example_sentence = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return (
            f"{self.word} "
            f"({self.source_language} → "
            f"{self.target_language})"
        )