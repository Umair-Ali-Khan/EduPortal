from django import forms
from .models import Student, Course, Result,Department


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