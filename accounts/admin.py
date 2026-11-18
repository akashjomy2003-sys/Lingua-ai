
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    list_display = (
        'username',
        'email',
        'role',
        'native_language',
        'learning_language',
        'learning_level',
        'is_staff',
    )

    list_filter = (
        'role',
        'is_staff',
        'is_active',
    )

    search_fields = (
        'username',
        'email',
    )

    fieldsets = UserAdmin.fieldsets + (
        (
            'Language Information',
            {
                'fields': (
                    'role',
                    'native_language',
                    'learning_language',
                    'learning_level',
                )
            }
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            'Language Information',
            {
                'fields': (
                    'role',
                    'native_language',
                    'learning_language',
                    'learning_level',
                )
            }
        ),
    )

    # Ordinary admins can only see student and mentor accounts
    def get_queryset(self, request):
        queryset = super().get_queryset(request)

        if request.user.is_superuser:
            return queryset

        return queryset.filter(
            role__in=['student', 'mentor'],
            is_staff=False,
            is_superuser=False
        )

    # Ordinary admins cannot create users through Django Admin
    def has_add_permission(self, request):
        return request.user.is_superuser

    # Ordinary admins cannot delete user accounts
    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    # Ordinary admins cannot change administrator accounts
    def has_change_permission(self, request, obj=None):

        if request.user.is_superuser:
            return True

        if obj is not None:
            return (
                obj.role in ['student', 'mentor']
                and not obj.is_staff
                and not obj.is_superuser
            )

        return super().has_change_permission(request)

    # Hide sensitive permission fields from ordinary admins
    def get_fieldsets(self, request, obj=None):

        if request.user.is_superuser:
            return super().get_fieldsets(request, obj)

        return (
            (
                'User Information',
                {
                    'fields': (
                        'username',
                        'password',
                    )
                }
            ),
            (
                'Personal Information',
                {
                    'fields': (
                        'first_name',
                        'last_name',
                        'email',
                    )
                }
            ),
            (
                'Language Information',
                {
                    'fields': (
                        'role',
                        'native_language',
                        'learning_language',
                        'learning_level',
                    )
                }
            ),
            (
                'Account Information',
                {
                    'fields': (
                        'is_active',
                        'last_login',
                        'date_joined',
                    )
                }
            ),
        )

    def get_readonly_fields(self, request, obj=None):

        if request.user.is_superuser:
            return super().get_readonly_fields(request, obj)

        return (
            'username',
            'password',
            'role',
            'last_login',
            'date_joined',
        )
