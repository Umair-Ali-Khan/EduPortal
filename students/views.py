from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Avg, Q, Count, Prefetch
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Student, Department, Course, Result
from .forms import StudentForm, CourseForm, ResultForm,DepartmentForm


def score_to_grade(s):
    if s >= 90: return "A"
    if s >= 80: return "B"
    if s >= 70: return "C"
    if s >= 60: return "D"
    return "F"


# ── Dashboard ──────────────────────────────────────────────────────────────────
@login_required
def dashboard(request):
    students = Student.objects.select_related("department").prefetch_related("results").all()

    q = request.GET.get("q", "")
    if q:
        students = students.filter(
            Q(name__icontains=q) | Q(student_id__icontains=q) | Q(email__icontains=q)
        )
    dept_id = request.GET.get("dept", "")
    if dept_id:
        students = students.filter(department_id=dept_id)

    students = students.annotate(avg=Avg("results__score"))

    grade_filter = request.GET.get("grade", "")
    grade_ranges = {"A": (90, 100), "B": (80, 89), "C": (70, 79), "D": (60, 69), "F": (0, 59)}
    if grade_filter in grade_ranges:
        lo, hi = grade_ranges[grade_filter]
        students = students.filter(avg__gte=lo, avg__lte=hi)

    sort = request.GET.get("sort", "name")
    direction = request.GET.get("dir", "asc")
    sort_map = {"name": "name", "score": "avg", "year": "year", "dept": "department__name"}
    sort_field = sort_map.get(sort, "name")
    if direction == "desc":
        sort_field = f"-{sort_field}"
    students = students.order_by(sort_field)

    paginator = Paginator(students, 8)
    page_obj = paginator.get_page(request.GET.get("page", 1))

    all_students = Student.objects.annotate(avg=Avg("results__score"))
    total = all_students.count()
    avg_score_val = all_students.aggregate(a=Avg("avg"))["a"] or 0
    avg_score = round(avg_score_val)
    passing = all_students.filter(avg__gte=70).count()
    failing = all_students.filter(avg__lt=60).count()

    context = {
        "page_obj": page_obj,
        "departments": Department.objects.all(),
        "total": total,
        "avg_score": avg_score,
        "avg_grade": score_to_grade(avg_score),
        "passing": passing,
        "failing": failing,
        "q": q,
        "dept_id": dept_id,
        "grade_filter": grade_filter,
        "sort": sort,
        "direction": direction,
        "filtered_count": paginator.count,
    }
    return render(request, "students/dashboard.html", context)


# ── Student CRUD ───────────────────────────────────────────────────────────────
@login_required
def student_detail(request, pk):
    student = get_object_or_404(
        Student.objects.select_related("department").prefetch_related(
            Prefetch("results", queryset=Result.objects.select_related("course").order_by("course__semester", "course__code"))
        ),
        pk=pk
    )
    results = student.results.all()
    total_credits = sum(r.course.credits for r in results)
    weighted = sum(r.score * r.course.credits for r in results)
    gpa = round(weighted / total_credits, 1) if total_credits else 0

    context = {
        "student": student,
        "results": results,
        "gpa": gpa,
        "total_credits": total_credits,
        "passed": student.passed_courses,
        "failed": student.failed_courses,
    }
    return render(request, "students/detail.html", context)


@login_required
def student_add(request):
    form = StudentForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Student added successfully.")
        return redirect("dashboard")
    return render(request, "students/form.html", {"form": form, "title": "Add Student"})


@login_required
def student_edit(request, pk):
    student = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, instance=student)
    if form.is_valid():
        form.save()
        messages.success(request, "Student updated.")
        return redirect("student_detail", pk=pk)
    return render(request, "students/form.html", {"form": form, "title": "Edit Student", "student": student})


@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        student.delete()
        messages.success(request, "Student deleted.")
        return redirect("dashboard")
    return render(request, "students/confirm_delete.html", {"student": student})


# ── Courses ────────────────────────────────────────────────────────────────────
@login_required
def course_list(request):
    courses = Course.objects.select_related("department").annotate(
        student_count=Count("results__student", distinct=True),
        avg=Avg("results__score"),
    )
    dept_id = request.GET.get("dept", "")
    if dept_id:
        courses = courses.filter(department_id=dept_id)
    q = request.GET.get("q", "")
    if q:
        courses = courses.filter(Q(name__icontains=q) | Q(code__icontains=q))
    courses = courses.order_by("department__name", "semester", "code")
    return render(request, "students/courses.html", {
        "courses": courses,
        "departments": Department.objects.all(),
        "dept_id": dept_id,
        "q": q,
    })


@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    results = Result.objects.filter(course=course).select_related("student").order_by("-score")
    avg = round(results.aggregate(a=Avg("score"))["a"] or 0)
    passing = results.filter(score__gte=50).count()
    context = {
        "course": course,
        "results": results,
        "avg": avg,
        "avg_grade": score_to_grade(avg),
        "passing": passing,
        "failing": results.count() - passing,
    }
    return render(request, "students/course_detail.html", context)


@login_required
def course_add(request):
    form = CourseForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Course added.")
        return redirect("course_list")
    return render(request, "students/form.html", {"form": form, "title": "Add Course"})


@login_required
def course_edit(request, pk):
    course = get_object_or_404(Course, pk=pk)
    form = CourseForm(request.POST or None, instance=course)
    if form.is_valid():
        form.save()
        messages.success(request, "Course updated.")
        return redirect("course_detail", pk=pk)
    return render(request, "students/form.html", {"form": form, "title": "Edit Course"})


@login_required
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        course.delete()
        messages.success(request, "Course deleted.")
        return redirect("course_list")
    return render(request, "students/confirm_delete.html", {"object": course, "name": str(course)})


# ── Results ────────────────────────────────────────────────────────────────────
@login_required
def result_add(request, student_pk):
    student = get_object_or_404(Student, pk=student_pk)
    initial = {"student": student}
    form = ResultForm(request.POST or None, initial=initial)
    if form.is_valid():
        form.save()
        messages.success(request, "Result added.")
        return redirect("student_detail", pk=student_pk)
    return render(request, "students/form.html", {"form": form, "title": f"Add Result — {student.name}", "student": student})


@login_required
def result_edit(request, pk):
    result = get_object_or_404(Result, pk=pk)
    form = ResultForm(request.POST or None, instance=result)
    if form.is_valid():
        form.save()
        messages.success(request, "Result updated.")
        return redirect("student_detail", pk=result.student_id)
    return render(request, "students/form.html", {"form": form, "title": "Edit Result"})


@login_required
def result_delete(request, pk):
    result = get_object_or_404(Result, pk=pk)
    if request.method == "POST":
        result.delete()
        messages.success(request, "Result deleted.")
        return redirect("student_detail", pk=result)
    return render(request, "students/confirm_delete.html", {"object": result, "name": str(result)})



@login_required
def department_list(request):
    department = Department.objects.all()
    # dept_id = request.GET.get("dept", "")
    # if dept_id:
    #     dep = department.filter(department_id=dept_id)
    q = request.GET.get("q", "")
    if q:
        department = department.filter(Q(name__icontains=q) | Q(id__icontains=q))
    return render(request, "students/department.html", {
        "departments": department,
        "q": q,
    })
    
    
    
@login_required
def department_add(request):
    form = DepartmentForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "department added.")
        return redirect("department")
    return render(request, "students/form.html", {"form": form, "title": "Add Department"})   


@login_required
def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == "POST":
        department.delete()
        messages.success(request, "department deleted.")
        return redirect("department")
    return render(request, "students/confirm_delete.html", {"object": department, "name": str(department)})



@login_required
def department_edit(request, pk):
    department = get_object_or_404(Department, pk=pk)
    form = DepartmentForm(request.POST or None, instance=department)
    if form.is_valid():
        form.save()
        messages.success(request, "Department updated.")
        return redirect("department")
    return render(request, "students/form.html", {"form": form, "title": "Edit Department"})




@login_required
def department_detail(request, pk):
    department = get_object_or_404(Department, pk=pk)
    context = {
        "department": department
    }
    return render(request, "students/department_detail.html", context)