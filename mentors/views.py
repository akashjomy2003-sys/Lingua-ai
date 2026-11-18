from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Avg
from django.views.decorators.http import require_POST
from .forms import (
    MentorCourseForm,
    CourseSectionForm,
    CourseLessonForm,
    MentorProfileForm,
    MentorReviewForm,
)

from .models import (
    MentorProfile,
    MentorCourse,
    CourseSection,
    CourseLesson,
    MentorReview,
    User
)
from learn.models import Language, LanguageLevel


@login_required
def available_mentors(request):

    mentors = MentorProfile.objects.filter(
        is_available=True,
        is_approved=True,
        user__is_active=True
    ).select_related('user')

    return render(
        request,
        'mentors/available.html',
        {'mentors': mentors}
    )

@login_required
def mentor_detail(request, mentor_id):
    mentor = get_object_or_404(
        MentorProfile.objects.select_related('user'),
        id=mentor_id,
        is_available=True,
        is_approved=True,
        user__is_active=True
    )

    courses = MentorCourse.objects.filter(
        mentor=mentor.user,
        is_published=True
    ).select_related('language', 'level')

    return render(
        request,
        'mentors/detail.html',
        {
            'mentor': mentor,
            'courses': courses,
        }
    )


# CREATE COURSE

@login_required
def create_course(request):
    if request.user.role != 'mentor':
        return redirect('home')

    if request.method == 'POST':
        form = MentorCourseForm(request.POST)

        if form.is_valid():
            course = form.save(commit=False)
            course.mentor = request.user
            course.save()

            messages.success(
                request,
                'Course created successfully!'
            )
            return redirect('my_courses')

    else:
        form = MentorCourseForm()

    return render(
        request,
        'mentors/create_course.html',
        {'form': form}
    )


# VIEW MY COURSES

@login_required
def my_courses(request):
    if request.user.role != 'mentor':
        return redirect('home')

    courses = MentorCourse.objects.filter(
        mentor=request.user
    ).select_related('language', 'level')

    return render(
        request,
        'mentors/my_courses.html',
        {'courses': courses}
    )


# EDIT COURSE

@login_required
def edit_course(request, course_id):
    if request.user.role != 'mentor':
        return redirect('home')

    course = get_object_or_404(
        MentorCourse,
        id=course_id,
        mentor=request.user
    )

    if request.method == 'POST':
        form = MentorCourseForm(
            request.POST,
            instance=course
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Course updated successfully!'
            )
            return redirect('my_courses')

    else:
        form = MentorCourseForm(instance=course)

    return render(
        request,
        'mentors/edit_course.html',
        {
            'form': form,
            'course': course,
        }
    )


# DELETE COURSE

@login_required
def delete_course(request, course_id):
    if request.user.role != 'mentor':
        return redirect('home')

    course = get_object_or_404(
        MentorCourse,
        id=course_id,
        mentor=request.user
    )

    if request.method == 'POST':
        course_title = course.title
        course.delete()

        messages.success(
            request,
            f'"{course_title}" was deleted successfully.'
        )
        return redirect('my_courses')

    return render(
        request,
        'mentors/delete_course.html',
        {'course': course}
    )


# MANAGE COURSE

@login_required
def manage_course(request, course_id):
    if request.user.role != 'mentor':
        return redirect('home')

    course = get_object_or_404(
        MentorCourse,
        id=course_id,
        mentor=request.user
    )

    sections = course.sections.prefetch_related('lessons')

    return render(
        request,
        'mentors/manage_course.html',
        {
            'course': course,
            'sections': sections,
        }
    )


# CREATE SECTION

@login_required
def create_section(request, course_id):
    if request.user.role != 'mentor':
        return redirect('home')

    course = get_object_or_404(
        MentorCourse,
        id=course_id,
        mentor=request.user
    )

    if request.method == 'POST':
        form = CourseSectionForm(request.POST)

        if form.is_valid():
            section = form.save(commit=False)
            section.course = course
            section.save()

            return redirect(
                'manage_course',
                course_id=course.id
            )
    else:
        form = CourseSectionForm()

    return render(
        request,
        'mentors/create_section.html',
        {
            'course': course,
            'form': form,
        }
    )


# CREATE LESSON

@login_required
def create_lesson(request, section_id):
    if request.user.role != 'mentor':
        return redirect('home')

    section = get_object_or_404(
        CourseSection,
        id=section_id,
        course__mentor=request.user
    )

    if request.method == 'POST':
        form = CourseLessonForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.section = section
            lesson.save()

            return redirect(
                'manage_course',
                course_id=section.course.id
            )
    else:
        form = CourseLessonForm()

    return render(
        request,
        'mentors/create_lesson.html',
        {
            'section': section,
            'course': section.course,
            'form': form,
        }
    )


# VIEW A LESSON

@login_required
def lesson_detail(request, lesson_id):
    if request.user.role != 'mentor':
        return redirect('home')

    lesson = get_object_or_404(
        CourseLesson.objects.select_related(
            'section__course'
        ),
        id=lesson_id,
        section__course__mentor=request.user
    )

    return render(
        request,
        'mentors/lesson_detail.html',
        {'lesson': lesson}
    )


# EDIT A LESSON

@login_required
def edit_lesson(request, lesson_id):
    if request.user.role != 'mentor':
        return redirect('home')

    lesson = get_object_or_404(
        CourseLesson.objects.select_related(
            'section__course'
        ),
        id=lesson_id,
        section__course__mentor=request.user
    )

    if request.method == 'POST':
        form = CourseLessonForm(
            request.POST,
            request.FILES,
            instance=lesson
        )

        if form.is_valid():
            form.save()

            return redirect(
                'manage_course',
                course_id=lesson.section.course.id
            )
    else:
        form = CourseLessonForm(instance=lesson)

    return render(
        request,
        'mentors/edit_lesson.html',
        {
            'lesson': lesson,
            'course': lesson.section.course,
            'section': lesson.section,
            'form': form,
        }
    )


# DELETE A LESSON

@login_required
def delete_lesson(request, lesson_id):
    if request.user.role != 'mentor':
        return redirect('home')

    lesson = get_object_or_404(
        CourseLesson.objects.select_related(
            'section__course'
        ),
        id=lesson_id,
        section__course__mentor=request.user
    )

    course_id = lesson.section.course.id

    if request.method == 'POST':
        lesson.delete()

        return redirect(
            'manage_course',
            course_id=course_id
        )

    return render(
        request,
        'mentors/delete_lesson.html',
        {'lesson': lesson}
    )


# STUDENT: VIEW A PUBLISHED MENTOR COURSE

@login_required
def student_course_detail(request, course_id):
    if request.user.role != 'student':
        return redirect('home')

    course = get_object_or_404(
        MentorCourse.objects.select_related(
            'mentor', 'language', 'level'
        ),
        id=course_id,
        is_published=True
    )

    sections = course.sections.filter(
        is_published=True
    ).prefetch_related('lessons')

    # Reviews visible to all students
    approved_reviews = MentorReview.objects.filter(
        course=course,
        is_approved=True
    ).select_related('student')

    # Calculate average rating from approved reviews
    rating_data = approved_reviews.aggregate(
        average=Avg('rating')
    )

    average_rating = rating_data['average'] or 0

    # Current student's review, if one exists
    my_review = MentorReview.objects.filter(
        course=course,
        student=request.user
    ).first()

    # Review form
    review_form = MentorReviewForm(
        instance=my_review if my_review else None
    )

    return render(
        request,
        'mentors/student_course_detail.html',
        {
            'course': course,
            'sections': sections,
            'approved_reviews': approved_reviews,
            'average_rating': average_rating,
            'review_count': approved_reviews.count(),
            'my_review': my_review,
            'review_form': review_form,
        }
    )

# STUDENT: VIEW A PUBLISHED LESSON

@login_required
def student_lesson_detail(request, lesson_id):
    if request.user.role != 'student':
        return redirect('home')

    lesson = get_object_or_404(
        CourseLesson.objects.select_related(
            'section__course',
            'section__course__mentor',
            'section__course__language',
            'section__course__level'
        ),
        id=lesson_id,
        is_published=True,
        section__is_published=True,
        section__course__is_published=True
    )

    return render(
        request,
        'mentors/student_lesson_detail.html',
        {
            'lesson': lesson,
            'course': lesson.section.course,
        }
    )
@login_required
def mentor_profile(request):
    if request.user.role != 'mentor':
        return redirect('home')

    profile, created = MentorProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        form = MentorProfileForm(
            request.POST,
            instance=profile
        )

        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Your mentor profile has been updated successfully.'
            )
            return redirect('mentor_profile')
    else:
        form = MentorProfileForm(instance=profile)

    return render(
        request,
        'mentors/mentor_profile.html',
        {
            'form': form,
            'profile': profile,
        }
    )


@login_required
def submit_review(request, course_id):
    if request.user.role != 'student' or not request.user.is_active:
        return redirect('home')

    course = get_object_or_404(
        MentorCourse,
        id=course_id,
        is_published=True
    )

    if request.method == 'POST':
        form = MentorReviewForm(request.POST)

        if form.is_valid():
            review, created = MentorReview.objects.update_or_create(
                course=course,
                student=request.user,
                defaults={
                    'rating': form.cleaned_data['rating'],
                    'comment': form.cleaned_data['comment'],
                    'is_approved': True,
                }
            )

            if created:
                messages.success(request, 'Your review has been published successfully!')
            else:
                messages.success(request, 'Your review has been updated successfully!')

        else:
            messages.error(request, 'Please check your rating and feedback.')

    return redirect('student_course_detail', course_id=course.id)



@login_required
def edit_review(request, review_id):
    if request.user.role != 'student':
        return redirect('home')

    review = get_object_or_404(
        MentorReview,
        id=review_id,
        student=request.user
    )

    if request.method == 'POST':
        form = MentorReviewForm(
            request.POST,
            instance=review
        )

        if form.is_valid():
            updated_review = form.save(commit=False)
            updated_review.is_approved = True
            updated_review.save()

            messages.success(
                request,
                'Your review has been updated successfully!'
            )

            return redirect(
                'student_course_detail',
                course_id=review.course.id
            )
    else:
        form = MentorReviewForm(instance=review)

    return render(
        request,
        'mentors/edit_review.html',
        {
            'form': form,
            'review': review,
        }
    )



@login_required
def delete_review(request, review_id):
    if request.user.role != 'student':
        return redirect('home')

    review = get_object_or_404(
        MentorReview,
        id=review_id,
        student=request.user
    )

    course_id = review.course.id

    if request.method == 'POST':
        review.delete()

        messages.success(
            request,
            'Your review has been deleted.'
        )

        return redirect(
            'student_course_detail',
            course_id=course_id
        )

    return render(
        request,
        'mentors/delete_review.html',
        {'review': review}
    )
# MENTOR: VIEW STUDENT FEEDBACK


@login_required
def mentor_feedback(request):
    if request.user.role != 'mentor':
        return redirect('home')

    reviews = MentorReview.objects.filter(
        course__mentor=request.user,
        is_approved=True
    ).select_related(
        'student',
        'course'
    ).order_by('-created_at')

    rating_data = reviews.aggregate(
        average=Avg('rating')
    )

    average_rating = rating_data['average'] or 0

    return render(
        request,
        'mentors/mentor_feedback.html',
        {
            'reviews': reviews,
            'average_rating': average_rating,
            'total_reviews': reviews.count(),
        }
    )

# ==========================================
# ADMIN: MENTOR MANAGEMENT
# ==========================================

@login_required
def admin_mentor_management(request):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('admin_login')

    mentors = MentorProfile.objects.select_related('user').filter(
        user__role='mentor'
    ).order_by('-created_at')

    # Search
    search_query = request.GET.get('search', '').strip()

    if search_query:
        from django.db.models import Q

        mentors = mentors.filter(
            Q(user__username__icontains=search_query) |
            Q(user__email__icontains=search_query) |
            Q(expertise__icontains=search_query)
        )

    # Approval filter
    approval_status = request.GET.get('approval', '')

    if approval_status == 'approved':
        mentors = mentors.filter(is_approved=True)

    elif approval_status == 'pending':
        mentors = mentors.filter(is_approved=False)

    # Availability filter
    availability = request.GET.get('availability', '')

    if availability == 'available':
        mentors = mentors.filter(is_available=True)

    elif availability == 'unavailable':
        mentors = mentors.filter(is_available=False)

    all_mentors = MentorProfile.objects.filter(
        user__role='mentor'
    )

    context = {
        'mentors': mentors,
        'search_query': search_query,
        'approval_status': approval_status,
        'availability': availability,

        'total_mentors': all_mentors.count(),

        'approved_mentors': all_mentors.filter(
            is_approved=True
        ).count(),

        'pending_mentors': all_mentors.filter(
            is_approved=False
        ).count(),

        'available_mentors': all_mentors.filter(
            is_available=True,
            is_approved=True,
            user__is_active=True
        ).count(),
    }

    return render(
        request,
        'mentors/admin_mentor_management.html',
        context
    )


@login_required
@require_POST
def admin_approve_mentor(request, mentor_id):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('admin_login')

    mentor = get_object_or_404(
        MentorProfile,
        id=mentor_id,
        user__role='mentor'
    )

    mentor.is_approved = True
    mentor.save(update_fields=['is_approved'])

    messages.success(
        request,
        f'{mentor.user.username} has been approved successfully.'
    )

    return redirect('admin_mentor_management')


@login_required
@require_POST
def admin_reject_mentor(request, mentor_id):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('admin_login')

    mentor = get_object_or_404(
        MentorProfile,
        id=mentor_id,
        user__role='mentor'
    )

    mentor.is_approved = False
    mentor.save(update_fields=['is_approved'])

    messages.warning(
        request,
        f'{mentor.user.username} is now pending approval.'
    )

    return redirect('admin_mentor_management')


@login_required
@require_POST
def admin_toggle_mentor_availability(request, mentor_id):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('admin_login')

    mentor = get_object_or_404(
        MentorProfile,
        id=mentor_id,
        user__role='mentor'
    )

    mentor.is_available = not mentor.is_available

    mentor.save(update_fields=['is_available'])

    messages.success(
        request,
        f'Availability updated for {mentor.user.username}.'
    )

    return redirect('admin_mentor_management')

# ==========================================
# ADMIN: REVIEWS MANAGEMENT
# ==========================================

from django.db.models import Q, Avg


@login_required
def admin_reviews_management(request):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('admin_login')

    reviews = MentorReview.objects.select_related(
        'student',
        'course',
        'course__mentor'
    ).order_by('-created_at')

    search_query = request.GET.get('search', '').strip()
    approval_status = request.GET.get('status', '')
    rating_filter = request.GET.get('rating', '')

    if search_query:
        reviews = reviews.filter(
            Q(student__username__icontains=search_query) |
            Q(student__email__icontains=search_query) |
            Q(course__title__icontains=search_query) |
            Q(course__mentor__username__icontains=search_query)
        )

    if approval_status == 'approved':
        reviews = reviews.filter(is_approved=True)

    elif approval_status == 'pending':
        reviews = reviews.filter(is_approved=False)

    if rating_filter in ['1', '2', '3', '4', '5']:
        reviews = reviews.filter(rating=int(rating_filter))

    all_reviews = MentorReview.objects.all()

    context = {
        'reviews': reviews,
        'search_query': search_query,
        'approval_status': approval_status,
        'rating_filter': rating_filter,

        'total_reviews': all_reviews.count(),

        'approved_reviews': all_reviews.filter(
            is_approved=True
        ).count(),

        'pending_reviews': all_reviews.filter(
            is_approved=False
        ).count(),

        'average_rating': all_reviews.filter(
            is_approved=True
        ).aggregate(
            average=Avg('rating')
        )['average'] or 0,
    }

    return render(
        request,
        'mentors/admin_reviews_management.html',
        context
    )


@login_required
@require_POST
def admin_approve_review(request, review_id):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('admin_login')

    review = get_object_or_404(
        MentorReview,
        id=review_id
    )

    review.is_approved = True
    review.save(update_fields=['is_approved'])

    messages.success(
        request,
        'Review restored and made visible.'
    )

    return redirect('admin_reviews_management')


@login_required
@require_POST
def admin_reject_review(request, review_id):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('admin_login')

    review = get_object_or_404(
        MentorReview,
        id=review_id
    )

    review.is_approved = False
    review.save(update_fields=['is_approved'])

    messages.success(
        request,
        'Review hidden successfully.'
    )

    return redirect('admin_reviews_management')

# ==========================================
# ADMIN: MENTOR COURSE MANAGEMENT
# ==========================================

@login_required
def admin_course_management(request):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('admin_login')

    courses = MentorCourse.objects.select_related(
        'mentor',
        'language',
        'level'
    ).order_by('-created_at')

    # Search by course title or mentor
    search_query = request.GET.get('search', '').strip()

    if search_query:
        courses = courses.filter(
            Q(title__icontains=search_query) |
            Q(mentor__username__icontains=search_query) |
            Q(mentor__email__icontains=search_query)
        )

    # Language filter
    language_filter = request.GET.get('language', '')

    if language_filter.isdigit():
        courses = courses.filter(
            language_id=int(language_filter)
        )

    # Level filter
    level_filter = request.GET.get('level', '')

    if level_filter.isdigit():
        courses = courses.filter(
            level_id=int(level_filter)
        )

    # Publication filter
    status_filter = request.GET.get('status', '')

    if status_filter == 'published':
        courses = courses.filter(is_published=True)

    elif status_filter == 'unpublished':
        courses = courses.filter(is_published=False)

    all_courses = MentorCourse.objects.all()

    context = {
        'courses': courses,
        'search_query': search_query,
        'language_filter': language_filter,
        'level_filter': level_filter,
        'status_filter': status_filter,

        'languages': Language.objects.all().order_by('name'),

        'levels': LanguageLevel.objects.select_related(
            'language'
        ).order_by('language__name', 'order'),

        'total_courses': all_courses.count(),

        'published_courses': all_courses.filter(
            is_published=True
        ).count(),

        'unpublished_courses': all_courses.filter(
            is_published=False
        ).count(),
    }

    return render(
        request,
        'mentors/admin_course_management.html',
        context
    )


# ==========================================
# ADMIN: PUBLISH / UNPUBLISH COURSE
# ==========================================

@login_required
@require_POST
def admin_toggle_course(request, course_id):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('admin_login')

    course = get_object_or_404(
        MentorCourse,
        id=course_id
    )

    course.is_published = not course.is_published

    course.save(update_fields=['is_published'])

    if course.is_published:
        messages.success(
            request,
            f'"{course.title}" has been published.'
        )
    else:
        messages.warning(
            request,
            f'"{course.title}" has been unpublished.'
        )

    return redirect('admin_course_management')


# ==========================================
# ADMIN: DELETE COURSE
# ==========================================

@login_required
def admin_delete_course(request, course_id):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('admin_login')

    course = get_object_or_404(
        MentorCourse.objects.select_related('mentor', 'language', 'level'),
        id=course_id
    )

    if request.method == 'POST':

        course_title = course.title

        course.delete()

        messages.success(
            request,
            f'"{course_title}" and its associated sections and lessons were deleted.'
        )

        return redirect('admin_course_management')

    return render(
        request,
        'mentors/admin_course_delete.html',
        {
            'course': course,
        }
    )
