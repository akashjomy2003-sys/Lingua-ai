from django.urls import path
from . import views

urlpatterns = [
    path(
        '',
        views.available_mentors,
        name='available_mentors'
    ),

    path(
        '<int:mentor_id>/',
        views.mentor_detail,
        name='mentor_detail'
    ),
    path(
    'create-course/',
    views.create_course,
    name='create_course'
    ),
    path('my-courses/', views.my_courses, name='my_courses'),
    path(
    'manage-course/<int:course_id>/',
    views.manage_course,
    name='manage_course'
    ),
    path(
    'manage-course/<int:course_id>/add-section/',
    views.create_section,
    name='create_section'
    ),
    path(
    'section/<int:section_id>/add-lesson/',
    views.create_lesson,
    name='create_lesson'
    ),
        path(
        'lesson/<int:lesson_id>/',
        views.lesson_detail,
        name='lesson_detail'
    ),
    path(
        'lesson/<int:lesson_id>/edit/',
        views.edit_lesson,
        name='edit_lesson'
    ),
    path(
        'lesson/<int:lesson_id>/delete/',
        views.delete_lesson,
        name='delete_lesson'
    ),
        path(
        'student-course/<int:course_id>/',
        views.student_course_detail,
        name='student_course_detail'
    ),
    path(
        'student-lesson/<int:lesson_id>/',
        views.student_lesson_detail,
        name='student_lesson_detail'
    ),
    path(
    'edit-course/<int:course_id>/',
    views.edit_course,
    name='edit_course'
    ),
    path(
    'delete-course/<int:course_id>/',
    views.delete_course,
    name='delete_course'
    ),
    path(
    'profile/',
    views.mentor_profile,
    name='mentor_profile'
    ),
    path(
    'course/<int:course_id>/review/',
    views.submit_review,
    name='submit_review'
    ),

    path(
    'review/<int:review_id>/edit/',
    views.edit_review,
    name='edit_review'
    ),

    path(
    'review/<int:review_id>/delete/',
    views.delete_review,
    name='delete_review'
    ),
    path(
    'course/<int:course_id>/review/',
    views.submit_review,
    name='submit_review'
    ),

    path(
    'review/<int:review_id>/edit/',
    views.edit_review,
    name='edit_review'
    ),

    path(
    'review/<int:review_id>/delete/',
    views.delete_review,
    name='delete_review'
    ),

    path(
    'mentor-feedback/',
    views.mentor_feedback,
    name='mentor_feedback'
    ),
    path(
    'admin-mentors/',
    views.admin_mentor_management,
    name='admin_mentor_management'
    ),

    path(
    'admin-mentors/<int:mentor_id>/approve/',
    views.admin_approve_mentor,
    name='admin_approve_mentor'
    ),

    path(
    'admin-mentors/<int:mentor_id>/reject/',
    views.admin_reject_mentor,
    name='admin_reject_mentor'
    ),

    path(
    'admin-mentors/<int:mentor_id>/toggle-availability/',
    views.admin_toggle_mentor_availability,
    name='admin_toggle_mentor_availability'
    ),
    path(
    'admin-reviews/',
    views.admin_reviews_management,
    name='admin_reviews_management'
    ),

    path(
    'admin-reviews/<int:review_id>/approve/',
    views.admin_approve_review,
    name='admin_approve_review'
    ),

    path(
    'admin-reviews/<int:review_id>/reject/',
    views.admin_reject_review,
    name='admin_reject_review'
    ),
    
    # ADMIN: COURSE MANAGEMENT

    path(
        'admin-courses/',
        views.admin_course_management,
        name='admin_course_management'
    ),

    path(
        'admin-courses/<int:course_id>/toggle/',
        views.admin_toggle_course,
        name='admin_toggle_course'
    ),

    path(
        'admin-courses/<int:course_id>/delete/',
        views.admin_delete_course,
        name='admin_delete_course'
    ),

]