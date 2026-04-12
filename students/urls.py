from django.urls import path
from . import views
from . import pdf_views
urlpatterns = [
    # Dashboard
    path("", views.dashboard, name="dashboard"),

    # Students
    path("student/<int:pk>/", views.student_detail, name="student_detail"),
    path("student/add/", views.student_add, name="student_add"),
    path("student/<int:pk>/edit/", views.student_edit, name="student_edit"),
    path("student/<int:pk>/delete/", views.student_delete, name="student_delete"),

    # Courses
    path("courses/", views.course_list, name="course_list"),
    path("courses/<int:pk>/", views.course_detail, name="course_detail"),
    path("courses/add/", views.course_add, name="course_add"),
    path("courses/<int:pk>/edit/", views.course_edit, name="course_edit"),
    path("courses/<int:pk>/delete/", views.course_delete, name="course_delete"),

    # Results
    path("student/<int:student_pk>/result/add/", views.result_add, name="result_add"),
    path("result/<int:pk>/edit/", views.result_edit, name="result_edit"),
    path("result/<int:pk>/delete/", views.result_delete, name="result_delete"),
    

    #pdf
    path("student_result_pdf/<int:pk>",pdf_views.student_result_pdf, name="student_result_pdf"), 
     
    
    
    #department
    path("department/",views.department_list,name="department"),
    path("department/<int:pk>/", views.department_detail, name="department_detail"),
    path("department/add/", views.department_add, name="department_add"),
    path("department/<int:pk>/edit/", views.department_edit, name="department_edit"),
    path("department/<int:pk>/delete/", views.department_delete, name="department_delete"), 
]
