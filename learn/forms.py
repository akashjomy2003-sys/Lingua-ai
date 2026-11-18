
from django import forms
from .models import Language,LanguageLevel,Lesson,Exercise,LessonProgress


class AdminLanguageForm(forms.ModelForm):

    class Meta:
        model = Language
        fields = [
            'name',
            'code',
            'native_name',
            'is_active',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: French'
            }),

            'code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: fr'
            }),

            'native_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: Français'
            }),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

from .models import LanguageLevel


class AdminLanguageLevelForm(forms.ModelForm):

    class Meta:
        model = LanguageLevel

        fields = [
            'code',
            'name',
            'description',
            'order',
            'is_active',
        ]

        widgets = {
            'code': forms.Select(attrs={
                'class': 'form-select'
            }),

            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: A1 - Beginner'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe this language level'
            }),

            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

class AdminLessonForm(forms.ModelForm):

    class Meta:
        model = Lesson

        fields = [
            'title',
            'description',
            'lesson_type',
            'content',
            'order',
            'is_active',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Example: Introduction to French'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Brief description of this lesson'
            }),

            'lesson_type': forms.Select(attrs={
                'class': 'form-select'
            }),

            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 10,
                'placeholder': 'Enter the lesson content here...'
            }),

            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

class AdminExerciseForm(forms.ModelForm):

    class Meta:
        model = Exercise

        fields = [
            'question_type',
            'question',
            'option_a',
            'option_b',
            'option_c',
            'option_d',
            'correct_answer',
            'explanation',
            'order',
            'is_active',
        ]

        widgets = {
            'question_type': forms.Select(attrs={
                'class': 'form-select'
            }),

            'question': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter the question'
            }),

            'option_a': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Option A'
            }),

            'option_b': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Option B'
            }),

            'option_c': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Option C'
            }),

            'option_d': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Option D'
            }),

            'correct_answer': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter the correct answer'
            }),

            'explanation': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Explain why this answer is correct'
            }),

            'order': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }

