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
    path('',views.web,name='web'),
    path(
        'register/',
        views.register_choice,
        name='register'
    ),

    path(
        'register/student/',
        views.student_register,
        name='student_register'
    ),

    path(
        'register/mentor/',
        views.mentor_register,
        name='mentor_register'
    ),
    path('login/', views.login_view, name='login'),
    path('home/', views.home, name='home'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path(
    'student-login/',
    views.student_login,
    name='student_login'
    ),

    path(
    'mentor-login/',
    views.mentor_login,
    name='mentor_login'
    ),

    path(
    'mentor-home/',
    views.mentor_home,
    name='mentor_home'
    ),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path(
    'admin-management/',
    views.manage_admins,
    name='manage_admins'
    ),
    path(
    'admin-users/',
    views.users_management,
    name='users_management'
    ),
    path(
    'admin-users/<int:user_id>/toggle-status/',
    views.toggle_user_status,
    name='toggle_user_status'
    ),
]