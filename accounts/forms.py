from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class RegisterForm(UserCreationForm):

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2',
        ]

        widgets = {

            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter username'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email'
            }),

        }


class ProfileForm(forms.ModelForm):

    class Meta:
        model = User

        fields = [
            'username',
            'email',
            'native_language',
            'learning_language',
            'learning_level',
        ]

        widgets = {

            'username': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'email': forms.EmailInput(attrs={
                'class': 'form-control'
            }),

            'native_language': forms.Select(
                choices=[
                    ('English', 'English'),
                    ('French', 'French'),
                    ('German', 'German'),
                ],
                attrs={
                    'class': 'form-select'
                }
            ),

            'learning_language': forms.Select(
                choices=[
                    ('English', 'English'),
                    ('French', 'French'),
                    ('German', 'German'),
                ],
                attrs={
                    'class': 'form-select'
                }
            ),

            'learning_level': forms.Select(
                choices=[
                    ('A1', 'A1 - Beginner'),
                    ('A2', 'A2 - Elementary'),
                    ('B1', 'B1 - Intermediate'),
                    ('B2', 'B2 - Upper Intermediate'),
                    ('C1', 'C1 - Advanced'),
                    ('C2', 'C2 - Proficient'),
                ],
                attrs={
                    'class': 'form-select'
                }
            ),
        }
class AdminCreationForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter admin email'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter admin username'
            }),
        }

    # ADD __init__ HERE
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name in ['username', 'email', 'password1', 'password2']:
            self.fields[field_name].widget.attrs.update({
                'class': 'form-control'
            })

    # KEEP YOUR EXISTING SAVE METHOD BELOW
    def save(self, commit=True):
        user = super().save(commit=False)

        user.role = 'admin'
        user.is_staff = True
        user.is_superuser = False

        if commit:
            user.save()

        return user