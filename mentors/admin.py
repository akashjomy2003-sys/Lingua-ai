from django.contrib import admin

from .models import (
    MentorProfile,
    MentorCourse,
    CourseSection,
    CourseLesson,
    MentorReview
)


@admin.register(MentorProfile)
class MentorProfileAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'experience_years',
        'is_available',
        'created_at',
    )

    list_filter = (
        'is_available',
    )

    search_fields = (
        'user__username',
        'user__email',
        'expertise',
    )


@admin.register(MentorCourse)
class MentorCourseAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'mentor',
        'language',
        'level',
        'is_published',
        'created_at',
    )

    list_filter = (
        'language',
        'level',
        'is_published',
    )

    search_fields = (
        'title',
        'description',
        'mentor__username',
    )


@admin.register(CourseSection)
class CourseSectionAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'course',
        'order',
        'is_published',
        'created_at',
    )

    list_filter = (
        'is_published',
    )

    search_fields = (
        'title',
        'course__title',
    )

    ordering = (
        'course',
        'order',
    )


@admin.register(CourseLesson)
class CourseLessonAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'section',
        'order',
        'is_published',
        'created_at',
    )

    list_filter = (
        'is_published',
    )

    search_fields = (
        'title',
        'content',
        'section__title',
        'section__course__title',
    )

    ordering = (
        'section',
        'order',
    )
@admin.register(MentorReview)
class MentorReviewAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'course',
        'rating',
        'is_approved',
        'created_at',
    )

    list_filter = (
        'rating',
        'is_approved',
        'created_at',
    )

    search_fields = (
        'student__username',
        'course__title',
        'comment',
    )

    list_editable = ('is_approved',)

    readonly_fields = (
        'created_at',
        'updated_at',
    )