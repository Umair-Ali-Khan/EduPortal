from django import forms
from .models import Student, Course, Result,Department
from django.contrib.auth.models import User

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ["student_id", "name", "email", "department", "year", "enrolled"]
        widgets = {
            "enrolled": forms.DateInput(attrs={"type": "date"}),
        }


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["code", "name", "department", "credits", "semester"]


class ResultForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ["student", "course", "score", "academic_year", "remarks"]
        widgets = {
            "score": forms.NumberInput(attrs={"min": 0, "max": 100}),
            "remarks": forms.TextInput(),
        }



class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ["name"]
        
        
        

class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password_confirm = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ["username", "email", "password"]

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password != password_confirm:
            raise forms.ValidationError("Passwords do not match")

        return cleaned_data        