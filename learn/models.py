from django.db import models


class Language(models.Model):

    name = models.CharField(
        max_length=50,
        unique=True
    )

    code = models.CharField(
        max_length=10,
        unique=True
    )

    native_name = models.CharField(
        max_length=50
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name
class LanguageLevel(models.Model):

    LEVEL_CHOICES = [
        ('A1', 'A1 - Beginner'),
        ('A2', 'A2 - Elementary'),
        ('B1', 'B1 - Intermediate'),
        ('B2', 'B2 - Upper Intermediate'),
        ('C1', 'C1 - Advanced'),
        ('C2', 'C2 - Proficient'),
    ]

    language = models.ForeignKey(
        Language,
        on_delete=models.CASCADE,
        related_name='levels'
    )

    code = models.CharField(
        max_length=2,
        choices=LEVEL_CHOICES
    )

    name = models.CharField(
        max_length=50
    )

    description = models.TextField(
        blank=True
    )

    order = models.PositiveIntegerField(
        default=1
    )

    is_active = models.BooleanField(
        default=True
    )

    class Meta:
        ordering = ['order']

        constraints = [
            models.UniqueConstraint(
                fields=['language', 'code'],
                name='unique_language_level'
            )
        ]

    def __str__(self):
        return f"{self.language.name} - {self.code}"
class Lesson(models.Model):

    LESSON_TYPE_CHOICES = [
        ('vocabulary', 'Vocabulary'),
        ('grammar', 'Grammar'),
        ('speaking', 'Speaking'),
        ('reading', 'Reading'),
        ('listening', 'Listening'),
        ('mixed', 'Mixed'),
    ]

    level = models.ForeignKey(
        LanguageLevel,
        on_delete=models.CASCADE,
        related_name='lessons'
    )

    title = models.CharField(
        max_length=150
    )

    description = models.TextField(
        blank=True
    )

    lesson_type = models.CharField(
        max_length=20,
        choices=LESSON_TYPE_CHOICES,
        default='mixed'
    )

    content = models.TextField(
        blank=True
    )

    order = models.PositiveIntegerField(
        default=1
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['order']

        constraints = [
            models.UniqueConstraint(
                fields=['level', 'order'],
                name='unique_lesson_order_per_level'
            )
        ]

    def __str__(self):
        return f"{self.level} - {self.title}"
class Exercise(models.Model):

    QUESTION_TYPE_CHOICES = [
        ('mcq', 'Multiple Choice'),
        ('fill_blank', 'Fill in the Blank'),
        ('translation', 'Translation'),
    ]

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='exercises'
    )

    question_type = models.CharField(
        max_length=20,
        choices=QUESTION_TYPE_CHOICES,
        default='mcq'
    )

    question = models.TextField()

    option_a = models.CharField(
        max_length=255,
        blank=True
    )

    option_b = models.CharField(
        max_length=255,
        blank=True
    )

    option_c = models.CharField(
        max_length=255,
        blank=True
    )

    option_d = models.CharField(
        max_length=255,
        blank=True
    )

    correct_answer = models.CharField(
        max_length=255
    )

    explanation = models.TextField(
        blank=True
    )

    order = models.PositiveIntegerField(
        default=1
    )

    is_active = models.BooleanField(
        default=True
    )

    def __str__(self):
        return f"{self.lesson.title} - Question {self.order}"

    class Meta:
        ordering = ['order']

        constraints = [
            models.UniqueConstraint(
                fields=['lesson', 'order'],
                name='unique_exercise_order_per_lesson'
            )
        ]
class LessonProgress(models.Model):

    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='lesson_progress'
    )

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='progress_records'
    )

    score = models.PositiveIntegerField(
        default=0
    )

    total_questions = models.PositiveIntegerField(
        default=0
    )

    completed = models.BooleanField(
        default=False
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    attempts = models.PositiveIntegerField(
        default=0
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'lesson'],
                name='unique_user_lesson_progress'
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.lesson.title}"        