from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, Feedback, Course, Quiz, Lecture, ENote

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=[('student','Student'),('teacher','Teacher')])
    class Meta:
        model = User
        fields = ['username','email','first_name','last_name','role','password1','password2']

class LoginForm(AuthenticationForm):
    pass

class FeedbackForm(forms.ModelForm):
    rating = forms.IntegerField(min_value=1, max_value=5)
    class Meta:
        model = Feedback
        fields = ['teacher','rating','comment']

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title','description','category','difficulty','emoji','duration']

class LectureForm(forms.ModelForm):
    class Meta:
        model = Lecture
        fields = ['title','youtube_url','description','order']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class ENoteForm(forms.ModelForm):
    class Meta:
        model = ENote
        fields = ['title','content','file']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 8}),
        }
