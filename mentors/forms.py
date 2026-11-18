from django import forms
from .models import (
    MentorCourse,
    CourseSection,
    CourseLesson,
    MentorProfile,
    MentorReview,
)
from learn.models import LanguageLevel
from .models import MentorProfile




class MentorCourseForm(forms.ModelForm):

    class Meta:
        model = MentorCourse

        fields = [
            'language',
            'level',
            'title',
            'description',
            'is_published',
        ]

        widgets = {

            'language': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),

            'level': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),

            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter course title'
                }
            ),

            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 5,
                    'placeholder': 'Describe your course'
                }
            ),

            'is_published': forms.CheckboxInput(
                attrs={
                    'class': 'form-check-input'
                }
            ),
        }

    def clean(self):

        cleaned_data = super().clean()

        language = cleaned_data.get('language')
        level = cleaned_data.get('level')

        if language and level:

            if level.language_id != language.id:

                raise forms.ValidationError(
                    'The selected level does not belong to the selected language.'
                )

        return cleaned_data


class CourseSectionForm(forms.ModelForm):

    class Meta:
        model = CourseSection

        fields = [
            'title',
            'description',
            'order',
            'is_published',
        ]

        widgets = {
            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. Greetings and Introductions'
                }
            ),

            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Describe what students will learn in this section...'
                }
            ),

            'order': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': 1
                }
            ),

            'is_published': forms.CheckboxInput(
                attrs={
                    'class': 'form-check-input'
                }
            ),
        }
class CourseLessonForm(forms.ModelForm):

    class Meta:
        model = CourseLesson

        fields = [
            'title',
            'description',
            'content',
            'pdf_file',
            'order',
            'is_published',
        ]

        widgets = {
            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'e.g. Basic French Greetings'
                }
            ),

            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 3,
                    'placeholder': 'Briefly describe what students will learn...'
                }
            ),

            'content': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 8,
                    'placeholder': 'Enter the lesson content here...'
                }
            ),

            'pdf_file': forms.ClearableFileInput(
                attrs={
                    'class': 'form-control',
                    'accept': '.pdf,application/pdf'
                }
            ),

            'order': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': 1
                }
            ),

            'is_published': forms.CheckboxInput(
                attrs={
                    'class': 'form-check-input'
                }
            ),
        }

    def clean_pdf_file(self):
        pdf_file = self.cleaned_data.get('pdf_file')

        if pdf_file:
            if not pdf_file.name.lower().endswith('.pdf'):
                raise forms.ValidationError(
                'Only PDF files are allowed.'
                )

            content_type = getattr(pdf_file, 'content_type', None)

            if content_type and content_type != 'application/pdf':
                raise forms.ValidationError(
                'Please upload a valid PDF file.'
                )

        return pdf_file




class MentorProfileForm(forms.ModelForm):
    class Meta:
        model = MentorProfile
        fields = [
            'bio',
            'expertise',
            'experience_years',
            'is_available',
        ]

        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Introduce yourself and your teaching style...',
            }),
            'expertise': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Languages, grammar, pronunciation, conversation...',
            }),
            'experience_years': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
            }),
            'is_available': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }


class MentorReviewForm(forms.ModelForm):

    class Meta:
        model = MentorReview
        fields = [
            'rating',
            'comment',
        ]

        widgets = {
            'rating': forms.HiddenInput(attrs={
                'id': 'id_rating'
            }),

            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Share your experience with this course...',
                'maxlength': 1000,
            }),
        }

