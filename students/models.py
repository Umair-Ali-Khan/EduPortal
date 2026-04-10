from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class Department(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Course(models.Model):
    SEMESTER_CHOICES = [(i, f"Semester {i}") for i in range(1, 9)]

    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=150)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name="courses")
    credits = models.PositiveSmallIntegerField(default=3)
    semester = models.PositiveSmallIntegerField(choices=SEMESTER_CHOICES, default=1)

    def __str__(self):
        return f"{self.code} – {self.name}"


class Student(models.Model):
    YEAR_CHOICES = [(i, f"Year {i}") for i in range(1, 5)]

    student_id = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True)
    year = models.IntegerField(choices=YEAR_CHOICES, default=1)
    enrolled = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student_id} – {self.name}"

    @property
    def average_score(self):
        results = self.results.all()
        if not results:
            return 0
        return round(sum(r.score for r in results) / len(results))

    @property
    def grade(self):
        s = self.average_score
        if s >= 90: return "A"
        if s >= 80: return "B"
        if s >= 70: return "C"
        if s >= 60: return "D"
        return "F"

    @property
    def status(self):
        s = self.average_score
        if s >= 70: return "Passing"
        if s >= 55: return "At Risk"
        return "Failing"

    @property
    def status_class(self):
        s = self.average_score
        if s >= 70: return "pass"
        if s >= 55: return "warn"
        return "fail"

    @property
    def passed_courses(self):
        return self.results.filter(score__gte=50).count()

    @property
    def failed_courses(self):
        return self.results.filter(score__lt=50).count()


class Result(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="results")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="results")
    score = models.IntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    academic_year = models.CharField(max_length=9, default="2024-25")
    remarks = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "course", "academic_year")
        ordering = ["course__code"]

    def __str__(self):
        return f"{self.student.name} – {self.course.code}: {self.score}"

    @property
    def grade(self):
        if self.score >= 90: return "A"
        if self.score >= 80: return "B"
        if self.score >= 70: return "C"
        if self.score >= 60: return "D"
        return "F"

    @property
    def grade_class(self):
        if self.score >= 70: return "pass"
        if self.score >= 50: return "warn"
        return "fail"

    @property
    def passed(self):
        return self.score >= 50
