from django.db import models
from accounts.models import User
from learn.models import Language, LanguageLevel
from django.core.validators import MinValueValidator, MaxValueValidator

class MentorProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='mentor_profile'
    )

    bio = models.TextField(
        blank=True
    )

    expertise = models.TextField(
        blank=True
    )

    experience_years = models.PositiveIntegerField(
        default=0
    )
    is_approved = models.BooleanField(
        default=True
    )
    is_available = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.user.username

class MentorCourse(models.Model):

    mentor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='mentor_courses'
    )

    language = models.ForeignKey(
        Language,
        on_delete=models.CASCADE,
        related_name='mentor_courses'
    )

    level = models.ForeignKey(
        LanguageLevel,
        on_delete=models.CASCADE,
        related_name='mentor_courses'
    )

    title = models.CharField(
        max_length=200
    )

    description = models.TextField()

    is_published = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.title
class CourseSection(models.Model):

    course = models.ForeignKey(
        MentorCourse,
        on_delete=models.CASCADE,
        related_name='sections'
    )

    title = models.CharField(
        max_length=200
    )

    description = models.TextField(
        blank=True
    )

    order = models.PositiveIntegerField(
        default=1
    )

    is_published = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.course.title} - {self.title}"
class CourseLesson(models.Model):

    section = models.ForeignKey(
        CourseSection,
        on_delete=models.CASCADE,
        related_name='lessons'
    )

    title = models.CharField(
        max_length=200
    )

    description = models.TextField(
        blank=True
    )

    content = models.TextField(
        blank=True
    )

    # NEW: PDF study material
    pdf_file = models.FileField(
        upload_to='course_pdfs/',
        blank=True,
        null=True
    )

    order = models.PositiveIntegerField(
        default=1
    )

    is_published = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.section.title} - {self.title}"

class MentorReview(models.Model):

    course = models.ForeignKey(
        MentorCourse,
        on_delete=models.CASCADE,
        related_name='reviews'
    )

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='mentor_reviews'
    )

    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    comment = models.TextField(
        blank=True,
        max_length=1000
    )

    is_approved = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['course', 'student'],
                name='unique_student_course_review'
            )
        ]

    def __str__(self):
        return f"{self.student.username} - {self.course.title} ({self.rating}/5)"
