"""
URL configuration for mainpro project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from . import views


urlpatterns = [
    path('', views.languages, name='languages'),

    path(
        'language/<int:language_id>/',
        views.language_detail,
        name='language_detail'
    ),
    path(
        'level/<int:level_id>/',
        views.lesson_list,
        name='lesson_list'
    ),
    path(
    'lesson/<int:lesson_id>/',
    views.lesson_detail,
    name='learn_lesson_detail'
    ),
    path(
    'lesson/<int:lesson_id>/practice/',
    views.exercise_page,
    name='exercise_page'
    ),
    path(
    'progress/',
    views.progress,
    name='progress'
    ),
    # Admin Language Management

    path(
    'admin/languages/',
    views.admin_language_management,
    name='admin_language_management'
    ),

    path(
    'admin/languages/add/',
    views.admin_add_language,
    name='admin_add_language'
    ),

    path(
    'admin/languages/<int:language_id>/edit/',
    views.admin_edit_language,
    name='admin_edit_language'
    ),

    path(
    'admin/languages/<int:language_id>/toggle/',
    views.admin_toggle_language,
    name='admin_toggle_language'
    ),
    path(
    'admin/languages/<int:language_id>/levels/',
    views.admin_level_management,
    name='admin_level_management'
    ),

    path(
    'admin/languages/<int:language_id>/levels/add/',
    views.admin_add_level,
    name='admin_add_level'
    ),

    path(
    'admin/levels/<int:level_id>/edit/',
    views.admin_edit_level,
    name='admin_edit_level'
    ),

    path(
    'admin/levels/<int:level_id>/toggle/',
    views.admin_toggle_level,
    name='admin_toggle_level'
    ),
    
path(
    'admin/levels/<int:level_id>/lessons/',
    views.admin_lesson_management,
    name='admin_lesson_management'
),

path(
    'admin/levels/<int:level_id>/lessons/add/',
    views.admin_add_lesson,
    name='admin_add_lesson'
),

path(
    'admin/lessons/<int:lesson_id>/edit/',
    views.admin_edit_lesson,
    name='admin_edit_lesson'
),

path(
    'admin/lessons/<int:lesson_id>/toggle/',
    views.admin_toggle_lesson,
    name='admin_toggle_lesson'
),

path(
    'admin/lessons/<int:lesson_id>/exercises/',
    views.admin_exercise_management,
    name='admin_exercise_management'
),

path(
    'admin/lessons/<int:lesson_id>/exercises/add/',
    views.admin_add_exercise,
    name='admin_add_exercise'
),

path(
    'admin/exercises/<int:exercise_id>/edit/',
    views.admin_edit_exercise,
    name='admin_edit_exercise'
),

path(
    'admin/exercises/<int:exercise_id>/toggle/',
    views.admin_toggle_exercise,
    name='admin_toggle_exercise'
),

]