from django.contrib import admin
from .models import Language,LanguageLevel,Lesson,Exercise,LessonProgress


@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'code',
        'native_name',
        'is_active',
        'created_at',
    )

    list_filter = (
        'is_active',
    )

    search_fields = (
        'name',
        'code',
        'native_name',
    )
@admin.register(LanguageLevel)
class LanguageLevelAdmin(admin.ModelAdmin):

    list_display = (
        'language',
        'code',
        'name',
        'order',
        'is_active',
    )

    list_filter = (
        'language',
        'code',
        'is_active',
    )

    search_fields = (
        'name',
        'code',
    )
@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'level',
        'lesson_type',
        'order',
        'is_active',
        'created_at',
    )

    list_filter = (
        'lesson_type',
        'level',
        'is_active',
    )

    search_fields = (
        'title',
        'description',
        'content',
    )

    ordering = (
        'level',
        'order',
    )
@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):

    list_display = (
        'lesson',
        'question_type',
        'order',
        'correct_answer',
        'is_active',
    )

    list_filter = (
        'question_type',
        'lesson',
        'is_active',
    )

    search_fields = (
        'question',
        'correct_answer',
        'explanation',
    )

    ordering = (
        'lesson',
        'order',
    )    
@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'lesson',
        'score',
        'total_questions',
        'completed',
        'attempts',
        'completed_at',
        'updated_at',
    )

    list_filter = (
        'completed',
        'lesson',
    )

    search_fields = (
        'user__username',
        'lesson__title',
    )

    ordering = (
        '-updated_at',
    )