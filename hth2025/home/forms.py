from django import forms
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Student, Location


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput) 

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if email and password:
            try:
                user_object = User.objects.get(email=email)
                user = authenticate(username=user_object.username, password=password)
                if not user:
                    raise forms.ValidationError("Invalid login credentials")
                self.user = user
            except User.DoesNotExist:
                raise forms.ValidationError("No account found with that email")
        return cleaned_data


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["email", "password1", "password2"]

    def clean_email(self):
        email = self.cleaned_data.get('email')
        allowed_domain = "bc.edu"

        if not email.endswith(f"@{allowed_domain}"):
            raise forms.ValidationError(f"Boston College email address required for this application.")
        return email

class UserInfoForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['initials', 'first_name', 'last_name', 'class_year', 'major', 'gender', 'profile_photo']

class PostForm(forms.Form):
    location_code = forms.ChoiceField(label="Location")
    details = forms.CharField(
        label="Details",
        widget=forms.Textarea(attrs={
            'placeholder': "Give a brief description of yourself so a match can find you! No personal information will be shared until you've confirmed a match.",
            'rows': 4
        })
    )

    def __init__(self, *args, student=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['location_code'].choices = [
            (loc.code, loc.name) for loc in Location.objects.all()
        ]
        self.student = student  # store for template access
