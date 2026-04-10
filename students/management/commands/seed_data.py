from django.core.management.base import BaseCommand
from students.models import Student, Department, Course, Result
import random

STUDENTS_DATA = [
    ("S1001","Aisha Karimi","a.karimi@uni.edu","Computer Science",3,"2022-09-01"),
    ("S1002","Omar Hassan","o.hassan@uni.edu","Mathematics",2,"2023-09-01"),
    ("S1003","Priya Nair","p.nair@uni.edu","Physics",4,"2021-09-01"),
    ("S1004","Chen Wei","c.wei@uni.edu","Engineering",1,"2024-09-01"),
    ("S1005","Sofia Mendez","s.mendez@uni.edu","Biology",3,"2022-09-01"),
    ("S1006","Tariq Abbas","t.abbas@uni.edu","Computer Science",2,"2023-09-01"),
    ("S1007","Lena Müller","l.muller@uni.edu","Mathematics",4,"2021-09-01"),
    ("S1008","James Osei","j.osei@uni.edu","Engineering",1,"2024-09-01"),
    ("S1009","Yuki Tanaka","y.tanaka@uni.edu","Physics",2,"2023-09-01"),
    ("S1010","Fatima Al-Sayed","f.alsayed@uni.edu","Biology",3,"2022-09-01"),
    ("S1011","Marco Ricci","m.ricci@uni.edu","Computer Science",4,"2021-09-01"),
    ("S1012","Amara Diallo","a.diallo@uni.edu","Mathematics",1,"2024-09-01"),
    ("S1013","Elina Saarinen","e.saarinen@uni.edu","Physics",2,"2023-09-01"),
    ("S1014","Ravi Sharma","r.sharma@uni.edu","Engineering",3,"2022-09-01"),
    ("S1015","Nadia Petrov","n.petrov@uni.edu","Biology",4,"2021-09-01"),
    ("S1016","Kwame Mensah","k.mensah@uni.edu","Computer Science",1,"2024-09-01"),
    ("S1017","Isabel Cruz","i.cruz@uni.edu","Mathematics",2,"2023-09-01"),
    ("S1018","Bilal Sheikh","b.sheikh@uni.edu","Physics",3,"2022-09-01"),
    ("S1019","Hannah Berg","h.berg@uni.edu","Engineering",4,"2021-09-01"),
    ("S1020","Daisuke Ito","d.ito@uni.edu","Biology",1,"2024-09-01"),
    ("S1021","Amani Okonkwo","a.okonkwo@uni.edu","Computer Science",2,"2023-09-01"),
    ("S1022","Lucas Fernandez","l.fernandez@uni.edu","Mathematics",3,"2022-09-01"),
    ("S1023","Zara Ahmed","z.ahmed@uni.edu","Physics",4,"2021-09-01"),
    ("S1024","Tom Bergmann","t.bergmann@uni.edu","Engineering",1,"2024-09-01"),
]

COURSES_DATA = [
    # (code, name, dept, credits, semester)
    ("CS101","Introduction to Programming","Computer Science",3,1),
    ("CS201","Data Structures","Computer Science",3,2),
    ("CS301","Algorithms","Computer Science",3,3),
    ("CS401","Machine Learning","Computer Science",3,4),
    ("CS402","Database Systems","Computer Science",3,4),
    ("MATH101","Calculus I","Mathematics",4,1),
    ("MATH201","Calculus II","Mathematics",4,2),
    ("MATH301","Linear Algebra","Mathematics",3,3),
    ("MATH401","Statistics","Mathematics",3,4),
    ("PHYS101","Classical Mechanics","Physics",4,1),
    ("PHYS201","Electromagnetism","Physics",4,2),
    ("PHYS301","Quantum Mechanics","Physics",3,3),
    ("ENG101","Engineering Drawing","Engineering",3,1),
    ("ENG201","Thermodynamics","Engineering",3,2),
    ("ENG301","Fluid Mechanics","Engineering",3,3),
    ("ENG401","Structural Analysis","Engineering",3,4),
    ("BIO101","Cell Biology","Biology",3,1),
    ("BIO201","Genetics","Biology",3,2),
    ("BIO301","Ecology","Biology",3,3),
    ("BIO401","Molecular Biology","Biology",3,4),
]

# Dept-specific course codes each student should get
DEPT_COURSES = {
    "Computer Science": ["CS101","CS201","CS301","MATH101","MATH301"],
    "Mathematics":      ["MATH101","MATH201","MATH301","MATH401","CS101"],
    "Physics":          ["PHYS101","PHYS201","PHYS301","MATH101","MATH201"],
    "Engineering":      ["ENG101","ENG201","ENG301","ENG401","MATH101"],
    "Biology":          ["BIO101","BIO201","BIO301","BIO401","MATH401"],
}

# Bias scores by student performance tier
SCORE_TIERS = {
    "S1001": (85,100), "S1002": (68,85), "S1003": (78,95),
    "S1004": (52,72),  "S1005": (88,100),"S1006": (40,62),
    "S1007": (80,95),  "S1008": (65,80), "S1009": (58,75),
    "S1010": (84,98),  "S1011": (75,92), "S1012": (35,58),
    "S1013": (68,82),  "S1014": (86,100),"S1015": (48,68),
    "S1016": (80,95),  "S1017": (62,80), "S1018": (55,72),
    "S1019": (90,100), "S1020": (72,88), "S1021": (38,58),
    "S1022": (82,96),  "S1023": (66,82), "S1024": (52,68),
}

class Command(BaseCommand):
    help = "Seed sample student, course and result data"

    def handle(self, *args, **kwargs):
        random.seed(42)

        # Departments
        depts = {}
        for d in set(s[3] for s in STUDENTS_DATA):
            obj, _ = Department.objects.get_or_create(name=d)
            depts[d] = obj

        # Students (remove old score field data)
        students = {}
        for sid, name, email, dept_name, year, enrolled in STUDENTS_DATA:
            s, _ = Student.objects.get_or_create(
                student_id=sid,
                defaults=dict(name=name, email=email, department=depts[dept_name],
                              year=year, enrolled=enrolled)
            )
            students[sid] = s

        # Courses
        courses = {}
        for code, name, dept_name, credits, semester in COURSES_DATA:
            c, _ = Course.objects.get_or_create(
                code=code,
                defaults=dict(name=name, department=depts[dept_name],
                              credits=credits, semester=semester)
            )
            courses[code] = c

        # Results
        for sid, name, email, dept_name, year, enrolled in STUDENTS_DATA:
            student = students[sid]
            lo, hi = SCORE_TIERS.get(sid, (60, 90))
            for code in DEPT_COURSES.get(dept_name, []):
                course = courses[code]
                score = random.randint(lo, hi)
                Result.objects.get_or_create(
                    student=student, course=course, academic_year="2024-25",
                    defaults={"score": score}
                )

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(STUDENTS_DATA)} students, {len(COURSES_DATA)} courses, results assigned."
        ))
