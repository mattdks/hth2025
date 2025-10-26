from django import forms
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Student


class LoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput) 

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email")
        password = cleaned_data.get("password")

        if email and password:
            user = authenticate(username=email, password=password)
            if not user or user.email != email:
                raise forms.ValidationError("Invalid login credentials")
            self.user = user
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