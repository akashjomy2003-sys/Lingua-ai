from django.db import models
from accounts.models import User


class Conversation(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ai_conversations'
    )

    learning_language = models.CharField(
        max_length=50
    )

    level = models.CharField(
        max_length=10
    )

    stage = models.CharField(
        max_length=100
    )

    title = models.CharField(
        max_length=200,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return (
            f"{self.user.username} - "
            f"{self.learning_language} - "
            f"{self.level}"
        )


class ConversationMessage(models.Model):

    ROLE_CHOICES = [
        ('user', 'User'),
        ('model', 'AI'),
    ]

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages'
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES
    )

    message = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return (
            f"{self.conversation} - "
            f"{self.role}"
        )