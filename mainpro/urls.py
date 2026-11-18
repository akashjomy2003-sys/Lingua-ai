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
from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings
from accounts import views as account_views

urlpatterns = [
    # Custom admin login
    path('admin/', account_views.admin_login, name='admin_login'),

    # Hidden Django Admin panel
    path('lingua-control-xyz/', admin.site.urls),

    path('', include('accounts.urls')),
    path('accounts/', include('accounts.urls')),
    path('learn/', include('learn.urls')),
    path('mentors/', include('mentors.urls')),
    path('ai/', include('ai_engine.urls')),
    path('dictionary/', include('dict.urls')),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
