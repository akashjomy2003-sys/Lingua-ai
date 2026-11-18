from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import user_passes_test
from .forms import AdminLanguageForm,AdminLanguageLevelForm,AdminLessonForm,AdminExerciseForm

from .models import (
    Language,
    LanguageLevel,
    Lesson,
    Exercise,
    LessonProgress
)


@login_required
def languages(request):

    if request.user.role != 'student':
        return redirect('mentor_home')

    languages = Language.objects.filter(
        is_active=True
    )

    return render(
        request,
        'learn/languages.html',
        {
            'languages': languages
        }
    )


@login_required
def language_detail(request, language_id):

    if request.user.role != 'student':
        return redirect('mentor_home')

    language = get_object_or_404(
        Language,
        id=language_id,
        is_active=True
    )

    levels = language.levels.filter(
        is_active=True
    )

    return render(
        request,
        'learn/language_detail.html',
        {
            'language': language,
            'levels': levels
        }
    )


@login_required
def lesson_list(request, level_id):

    if request.user.role != 'student':
        return redirect('mentor_home')

    level = get_object_or_404(
        LanguageLevel,
        id=level_id,
        is_active=True
    )

    lessons = level.lessons.filter(
        is_active=True
    )

    return render(
        request,
        'learn/lesson_list.html',
        {
            'level': level,
            'lessons': lessons
        }
    )


@login_required
def lesson_detail(request, lesson_id):

    if request.user.role != 'student':
        return redirect('mentor_home')

    lesson = get_object_or_404(
        Lesson,
        id=lesson_id,
        is_active=True
    )

    return render(
        request,
        'learn/lesson_detail.html',
        {
            'lesson': lesson
        }
    )


@login_required
def exercise_page(request, lesson_id):

    if request.user.role != 'student':
        return redirect('mentor_home')

    lesson = get_object_or_404(
        Lesson,
        id=lesson_id,
        is_active=True
    )

    exercises = lesson.exercises.filter(
        is_active=True
    )

    if request.method == 'POST':

        score = 0
        results = []

        for exercise in exercises:

            user_answer = request.POST.get(
                f'question_{exercise.id}',
                ''
            ).strip()

            correct_answer = exercise.correct_answer.strip()

            is_correct = (
                user_answer.lower()
                == correct_answer.lower()
            )

            if is_correct:
                score += 1

            results.append({
                'exercise': exercise,
                'user_answer': user_answer,
                'is_correct': is_correct,
            })

        total_questions = exercises.count()

        progress, created = LessonProgress.objects.get_or_create(
            user=request.user,
            lesson=lesson
        )

        progress.score = score
        progress.total_questions = total_questions
        progress.attempts += 1
        progress.completed = True
        progress.completed_at = timezone.now()
        progress.save()

        return render(
            request,
            'learn/exercise_result.html',
            {
                'lesson': lesson,
                'score': score,
                'total': total_questions,
                'results': results,
            }
        )

    return render(
        request,
        'learn/exercise_page.html',
        {
            'lesson': lesson,
            'exercises': exercises
        }
    )


@login_required
def progress(request):

    if request.user.role != 'student':
        return redirect('mentor_home')

    lessons = Lesson.objects.filter(
        level__is_active=True,
        is_active=True
    ).select_related(
        'level',
        'level__language'
    )

    progress_records = LessonProgress.objects.filter(
        user=request.user
    ).select_related(
        'lesson'
    )

    progress_map = {
        record.lesson_id: record
        for record in progress_records
    }

    lesson_data = []

    for lesson in lessons:

        record = progress_map.get(lesson.id)

        if record:

            percentage = round(
                (record.score / record.total_questions) * 100
            ) if record.total_questions > 0 else 0

        else:

            percentage = 0

        lesson_data.append({
            'lesson': lesson,
            'progress': record,
            'percentage': percentage,
        })

    completed_lessons = sum(
        1
        for item in lesson_data
        if item['progress']
        and item['progress'].completed
    )

    total_lessons = len(lesson_data)

    overall_percentage = round(
        (completed_lessons / total_lessons) * 100
    ) if total_lessons > 0 else 0

    return render(
        request,
        'learn/progress.html',
        {
            'lesson_data': lesson_data,
            'completed_lessons': completed_lessons,
            'total_lessons': total_lessons,
            'overall_percentage': overall_percentage,
        }
    )

# ==========================================
# ADMIN LANGUAGE MANAGEMENT
# ==========================================

def is_admin_user(user):
    return user.is_authenticated and user.is_active and user.is_staff


@login_required
@user_passes_test(is_admin_user)
def admin_language_management(request):

    languages = Language.objects.all().order_by('name')

    context = {
        'languages': languages,
        'total_languages': languages.count(),
        'active_languages': languages.filter(is_active=True).count(),
        'inactive_languages': languages.filter(is_active=False).count(),
    }

    return render(
        request,
        'learn/admin_language_management.html',
        context
    )


@login_required
@user_passes_test(is_admin_user)
def admin_add_language(request):

    if request.method == 'POST':
        form = AdminLanguageForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Language added successfully!')
            return redirect('admin_language_management')

    else:
        form = AdminLanguageForm()

    return render(
        request,
        'learn/admin_language_form.html',
        {
            'form': form,
            'page_title': 'Add New Language',
        }
    )


@login_required
@user_passes_test(is_admin_user)
def admin_edit_language(request, language_id):

    language = get_object_or_404(Language, id=language_id)

    if request.method == 'POST':
        form = AdminLanguageForm(request.POST, instance=language)

        if form.is_valid():
            form.save()
            messages.success(request, 'Language updated successfully!')
            return redirect('admin_language_management')

    else:
        form = AdminLanguageForm(instance=language)

    return render(
        request,
        'learn/admin_language_form.html',
        {
            'form': form,
            'page_title': 'Edit Language',
            'language': language,
        }
    )


@login_required
@user_passes_test(is_admin_user)
@require_POST
def admin_toggle_language(request, language_id):

    language = get_object_or_404(Language, id=language_id)

    language.is_active = not language.is_active
    language.save(update_fields=['is_active'])

    if language.is_active:
        messages.success(
            request,
            f'{language.name} activated successfully!'
        )
    else:
        messages.success(
            request,
            f'{language.name} deactivated successfully!'
        )

    return redirect('admin_language_management')

# ==========================================
# ADMIN LANGUAGE LEVEL MANAGEMENT
# ==========================================

@login_required
@user_passes_test(is_admin_user)
def admin_level_management(request, language_id):

    language = get_object_or_404(Language, id=language_id)

    levels = language.levels.all().order_by('order')

    context = {
        'language': language,
        'levels': levels,
        'total_levels': levels.count(),
        'active_levels': levels.filter(is_active=True).count(),
        'inactive_levels': levels.filter(is_active=False).count(),
    }

    return render(
        request,
        'learn/admin_level_management.html',
        context
    )


@login_required
@user_passes_test(is_admin_user)
def admin_add_level(request, language_id):

    language = get_object_or_404(Language, id=language_id)

    if request.method == 'POST':

        form = AdminLanguageLevelForm(request.POST)

        if form.is_valid():

            level = form.save(commit=False)
            level.language = language
            level.save()

            messages.success(
                request,
                'Language level added successfully!'
            )

            return redirect(
                'admin_level_management',
                language_id=language.id
            )

    else:
        form = AdminLanguageLevelForm()

    return render(
        request,
        'learn/admin_level_form.html',
        {
            'form': form,
            'language': language,
            'page_title': 'Add Language Level',
        }
    )


@login_required
@user_passes_test(is_admin_user)
def admin_edit_level(request, level_id):

    level = get_object_or_404(
        LanguageLevel,
        id=level_id
    )

    if request.method == 'POST':

        form = AdminLanguageLevelForm(
            request.POST,
            instance=level
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Language level updated successfully!'
            )

            return redirect(
                'admin_level_management',
                language_id=level.language_id
            )

    else:
        form = AdminLanguageLevelForm(instance=level)

    return render(
        request,
        'learn/admin_level_form.html',
        {
            'form': form,
            'language': level.language,
            'level': level,
            'page_title': 'Edit Language Level',
        }
    )


@login_required
@user_passes_test(is_admin_user)
@require_POST
def admin_toggle_level(request, level_id):

    level = get_object_or_404(
        LanguageLevel,
        id=level_id
    )

    level.is_active = not level.is_active
    level.save(update_fields=['is_active'])

    messages.success(
        request,
        f'{level.code} status updated successfully!'
    )

    return redirect(
        'admin_level_management',
        language_id=level.language_id
    )

# ==========================================
# ADMIN LESSON MANAGEMENT
# ==========================================

@login_required
@user_passes_test(is_admin_user)
def admin_lesson_management(request, level_id):

    level = get_object_or_404(
        LanguageLevel.objects.select_related('language'),
        id=level_id
    )

    lessons = level.lessons.all().order_by('order')

    context = {
        'level': level,
        'lessons': lessons,
        'total_lessons': lessons.count(),
        'active_lessons': lessons.filter(is_active=True).count(),
        'inactive_lessons': lessons.filter(is_active=False).count(),
    }

    return render(
        request,
        'learn/admin_lesson_management.html',
        context
    )


@login_required
@user_passes_test(is_admin_user)
def admin_add_lesson(request, level_id):

    level = get_object_or_404(LanguageLevel, id=level_id)

    if request.method == 'POST':

        form = AdminLessonForm(request.POST)

        if form.is_valid():

            lesson = form.save(commit=False)
            lesson.level = level
            lesson.save()

            messages.success(
                request,
                'Lesson added successfully!'
            )

            return redirect(
                'admin_lesson_management',
                level_id=level.id
            )

    else:
        form = AdminLessonForm(
            initial={
                'order': level.lessons.count() + 1,
                'is_active': True
            }
        )

    return render(
        request,
        'learn/admin_lesson_form.html',
        {
            'form': form,
            'level': level,
            'page_title': 'Add New Lesson',
        }
    )


@login_required
@user_passes_test(is_admin_user)
def admin_edit_lesson(request, lesson_id):

    lesson = get_object_or_404(
        Lesson.objects.select_related('level', 'level__language'),
        id=lesson_id
    )

    if request.method == 'POST':

        form = AdminLessonForm(
            request.POST,
            instance=lesson
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Lesson updated successfully!'
            )

            return redirect(
                'admin_lesson_management',
                level_id=lesson.level_id
            )

    else:
        form = AdminLessonForm(instance=lesson)

    return render(
        request,
        'learn/admin_lesson_form.html',
        {
            'form': form,
            'level': lesson.level,
            'lesson': lesson,
            'page_title': 'Edit Lesson',
        }
    )


@login_required
@user_passes_test(is_admin_user)
@require_POST
def admin_toggle_lesson(request, lesson_id):

    lesson = get_object_or_404(Lesson, id=lesson_id)

    lesson.is_active = not lesson.is_active
    lesson.save(update_fields=['is_active'])

    messages.success(
        request,
        f'"{lesson.title}" status updated successfully!'
    )

    return redirect(
        'admin_lesson_management',
        level_id=lesson.level_id
    )

# ==========================================
# ADMIN EXERCISE MANAGEMENT
# ==========================================

@login_required
@user_passes_test(is_admin_user)
def admin_exercise_management(request, lesson_id):

    lesson = get_object_or_404(
        Lesson.objects.select_related(
            'level',
            'level__language'
        ),
        id=lesson_id
    )

    exercises = lesson.exercises.all().order_by('order')

    context = {
        'lesson': lesson,
        'exercises': exercises,
        'total_exercises': exercises.count(),
        'active_exercises': exercises.filter(is_active=True).count(),
        'inactive_exercises': exercises.filter(is_active=False).count(),
    }

    return render(
        request,
        'learn/admin_exercise_management.html',
        context
    )


@login_required
@user_passes_test(is_admin_user)
def admin_add_exercise(request, lesson_id):

    lesson = get_object_or_404(Lesson, id=lesson_id)

    if request.method == 'POST':

        form = AdminExerciseForm(request.POST)

        if form.is_valid():

            exercise = form.save(commit=False)
            exercise.lesson = lesson
            exercise.save()

            messages.success(
                request,
                'Exercise added successfully!'
            )

            return redirect(
                'admin_exercise_management',
                lesson_id=lesson.id
            )

    else:

        form = AdminExerciseForm(
            initial={
                'order': lesson.exercises.count() + 1,
                'is_active': True
            }
        )

    return render(
        request,
        'learn/admin_exercise_form.html',
        {
            'form': form,
            'lesson': lesson,
            'page_title': 'Add New Exercise',
        }
    )


@login_required
@user_passes_test(is_admin_user)
def admin_edit_exercise(request, exercise_id):

    exercise = get_object_or_404(
        Exercise.objects.select_related(
            'lesson',
            'lesson__level',
            'lesson__level__language'
        ),
        id=exercise_id
    )

    if request.method == 'POST':

        form = AdminExerciseForm(
            request.POST,
            instance=exercise
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Exercise updated successfully!'
            )

            return redirect(
                'admin_exercise_management',
                lesson_id=exercise.lesson_id
            )

    else:

        form = AdminExerciseForm(instance=exercise)

    return render(
        request,
        'learn/admin_exercise_form.html',
        {
            'form': form,
            'lesson': exercise.lesson,
            'exercise': exercise,
            'page_title': 'Edit Exercise',
        }
    )


@login_required
@user_passes_test(is_admin_user)
@require_POST
def admin_toggle_exercise(request, exercise_id):

    exercise = get_object_or_404(
        Exercise,
        id=exercise_id
    )

    exercise.is_active = not exercise.is_active

    exercise.save(update_fields=['is_active'])

    messages.success(
        request,
        'Exercise status updated successfully!'
    )

    return redirect(
        'admin_exercise_management',
        lesson_id=exercise.lesson_id
    )
