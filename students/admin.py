from django.contrib import admin
from .models import Student, Department, Course, Result


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ["name"]


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ["code", "name", "department", "credits", "semester"]
    list_filter = ["department", "semester"]
    search_fields = ["code", "name"]


class ResultInline(admin.TabularInline):
    model = Result
    extra = 1


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ["student_id", "name", "department", "year", "enrolled"]
    list_filter = ["department", "year"]
    search_fields = ["name", "student_id", "email"]
    inlines = [ResultInline]


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ["student", "course", "score", "grade", "academic_year"]
    list_filter = ["academic_year", "course__department"]
    search_fields = ["student__name", "course__name", "course__code"]

    @admin.display(description="Grade")
    def grade(self, obj):
        return obj.grade
