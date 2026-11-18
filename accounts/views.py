from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm,ProfileForm
from django.contrib import messages
from mentors.models import MentorProfile
from django.utils.http import url_has_allowed_host_and_scheme
from .forms import AdminCreationForm
from .models import User
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST
import json
from datetime import timedelta

from django.db.models import Count, Avg
from django.db.models.functions import TruncDate,TruncMonth
from django.utils import timezone

from mentors.models import MentorCourse, MentorReview
from learn.models import Language, LanguageLevel, Lesson, Exercise

def web(request):
    return render(request,'accounts/web.html')
def register_choice(request):

    return render(
        request,
        'accounts/register_choice.html'
    )


def student_register(request):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)

            user.role = 'student'

            user.save()

            return redirect('student_login')

    else:

        form = RegisterForm()

    return render(
        request,
        'accounts/register.html',
        {
            'form': form,
            'role': 'Student'
        }
    )


def mentor_register(request):

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save(commit=False)
            user.role = 'mentor'
            user.save()

            # Automatically create the mentor profile
            MentorProfile.objects.get_or_create(
                user=user,
                defaults={
                    'is_available': True,
                    'experience_years': 0,
                }
            )

            messages.success(
                request,
                'Mentor account created successfully!'
            )

            return redirect('mentor_login')

    else:
        form = RegisterForm()

    return render(
        request,
        'accounts/register.html',
        {
            'form': form,
            'role': 'Mentor'
        }
    )


def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('home')

        else:

            return render(request, 'accounts/login.html', {
                'error': 'Invalid username or password.'
            })

    return render(request, 'accounts/login.html')


@login_required
def home(request):

    return render(
        request,
        'accounts/home.html'
    )
def logout_view(request):
    logout(request)
    return redirect('web')
@login_required
def profile(request):

    if request.method == 'POST':

        form = ProfileForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()
            return redirect('profile')

    else:

        form = ProfileForm(
            instance=request.user
        )

    return render(
        request,
        'accounts/profile.html',
        {
            'form': form
        }
    )

def student_login(request):

    # Clear old notifications from previous activities
    list(messages.get_messages(request))

    error = None

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        account = User.objects.filter(
            username=username,
            role='student'
        ).first()

        if account and account.check_password(password):

            if not account.is_active:
                error = 'Your student account has been restricted. Please contact the administrator.'

            else:
                user = authenticate(
                    request,
                    username=username,
                    password=password
                )

                if user is not None:
                    login(request, user)
                    return redirect('home')

                error = 'Invalid student username or password.'

        else:
            error = 'Invalid student username or password.'

    return render(
        request,
        'accounts/student_login.html',
        {'error': error}
    )

def mentor_login(request):

    # Clear old notifications from previous activities
    list(messages.get_messages(request))

    error = None

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        account = User.objects.filter(
            username=username,
            role='mentor'
        ).first()

        if account and account.check_password(password):

            if not account.is_active:
                error = 'Your mentor account has been restricted. Please contact the administrator.'

            else:
                user = authenticate(
                    request,
                    username=username,
                    password=password
                )

                if user is not None:
                    login(request, user)
                    return redirect('mentor_home')

                error = 'Invalid mentor username or password.'

        else:
            error = 'Invalid mentor username or password.'

    return render(
        request,
        'accounts/mentor_login.html',
        {'error': error}
    )

@login_required
def mentor_home(request):

    if request.user.role != 'mentor':
        return redirect('home')

    return render(
        request,
        'accounts/mentor_home.html'
    )
def admin_login(request):
    # Clear old notifications from previous activities
    list(messages.get_messages(request))

    if request.user.is_authenticated and request.user.is_active and request.user.is_staff:
        return redirect('admin_dashboard')

    next_url = request.POST.get('next') or request.GET.get('next', '')
    error = None

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_active and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')

        error = 'Invalid admin username or password.'

    return render(
        request,
        'accounts/admin_login.html',
        {'next': next_url, 'error': error}
    )


@login_required
def admin_dashboard(request):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have admin access.')
        return redirect('admin_login')

    # -------------------------------
    # STUDENT STATISTICS
    # -------------------------------

    total_students = User.objects.filter(
        role='student'
    ).count()

    active_students = User.objects.filter(
        role='student',
        is_active=True
    ).count()

    # -------------------------------
    # MENTOR STATISTICS
    # -------------------------------

    total_mentors = User.objects.filter(
        role='mentor'
    ).count()

    approved_mentors = MentorProfile.objects.filter(
        user__role='mentor',
        is_approved=True
    ).count()

    pending_mentors = MentorProfile.objects.filter(
        user__role='mentor',
        is_approved=False
    ).count()

    # -------------------------------
    # COURSE STATISTICS
    # -------------------------------

    total_courses = MentorCourse.objects.count()

    published_courses = MentorCourse.objects.filter(
        is_published=True
    ).count()

    unpublished_courses = MentorCourse.objects.filter(
        is_published=False
    ).count()

    # -------------------------------
    # REVIEW STATISTICS
    # -------------------------------

    total_reviews = MentorReview.objects.count()

    # -------------------------------
    # STUDENT REGISTRATION CHART
    # Last 6 months
    # -------------------------------

    current_date = timezone.now()
    six_months_ago = current_date - timedelta(days=185)

    monthly_registrations = (
        User.objects.filter(
            role='student',
            date_joined__gte=six_months_ago
        )
        .annotate(month=TruncMonth('date_joined'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )

    registration_data = {
        item['month'].strftime('%Y-%m'): item['total']
        for item in monthly_registrations
    }

    chart_labels = []
    chart_values = []

    for i in range(5, -1, -1):

        month_date = current_date.replace(day=1) - timedelta(days=i * 30)

        month_key = month_date.strftime('%Y-%m')

        chart_labels.append(month_date.strftime('%b %Y'))

        chart_values.append(
            registration_data.get(month_key, 0)
        )

    # -------------------------------
    # DASHBOARD CONTEXT
    # -------------------------------

    context = {
        'total_students': total_students,
        'active_students': active_students,

        'total_mentors': total_mentors,
        'approved_mentors': approved_mentors,
        'pending_mentors': pending_mentors,

        'total_courses': total_courses,
        'published_courses': published_courses,
        'unpublished_courses': unpublished_courses,

        'total_reviews': total_reviews,

        'chart_labels_json': json.dumps(chart_labels),
        'chart_values_json': json.dumps(chart_values),
    }

    return render(
        request,
        'accounts/admin_dashboard.html',
        context
    )


@login_required
def users_management(request):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('admin_login')

    users = User.objects.filter(
        role__in=['student', 'mentor'],
        is_staff=False,
        is_superuser=False
    ).order_by('-date_joined')

    # Search by username or email
    search_query = request.GET.get('search', '').strip()

    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    # Filter by role
    selected_role = request.GET.get('role', '')

    if selected_role in ['student', 'mentor']:
        users = users.filter(role=selected_role)

    # Filter by account status
    selected_status = request.GET.get('status', '')

    if selected_status == 'active':
        users = users.filter(is_active=True)

    elif selected_status == 'inactive':
        users = users.filter(is_active=False)

    context = {
        'users': users,
        'search_query': search_query,
        'selected_role': selected_role,
        'selected_status': selected_status,
        'total_users': User.objects.filter(
            role__in=['student', 'mentor'],
            is_staff=False,
            is_superuser=False
        ).count(),
        'total_students': User.objects.filter(
            role='student',
            is_staff=False,
            is_superuser=False
        ).count(),
        'total_mentors': User.objects.filter(
            role='mentor',
            is_staff=False,
            is_superuser=False
        ).count(),
        'active_users': User.objects.filter(
            role__in=['student', 'mentor'],
            is_staff=False,
            is_superuser=False,
            is_active=True
        ).count(),
    }

    return render(
        request,
        'accounts/users_management.html',
        context
    )


@login_required
@require_POST
def toggle_user_status(request, user_id):

    if not request.user.is_active or not request.user.is_staff:
        messages.error(request, 'You do not have permission to perform this action.')
        return redirect('admin_login')

    user = get_object_or_404(
        User,
        id=user_id,
        role__in=['student', 'mentor'],
        is_staff=False,
        is_superuser=False
    )

    user.is_active = not user.is_active
    user.save(update_fields=['is_active'])

    if user.is_active:
        messages.success(
            request,
            f'{user.username} has been activated successfully.'
        )
    else:
        messages.success(
            request,
            f'{user.username} has been deactivated successfully.'
        )

    return redirect('users_management')
@login_required
def manage_admins(request):

    if not request.user.is_active or not request.user.is_superuser:
        messages.error(
            request,
            'Only the superadmin can manage administrator accounts.'
        )
        return redirect('admin_dashboard')

    if request.method == 'POST':
        form = AdminCreationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Administrator account created successfully!'
            )

            return redirect('manage_admins')

    else:
        form = AdminCreationForm()

    admins = User.objects.filter(
        Q(role='admin') | Q(is_superuser=True)
    ).order_by('-date_joined')

    return render(
        request,
        'accounts/manage_admins.html',
        {
            'form': form,
            'admins': admins
        }
    )