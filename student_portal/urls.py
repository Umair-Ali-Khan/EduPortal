from django.contrib import admin
from django.urls import path, include
from students import auth_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth_views.login_view, name="login"),
    path("logout/", auth_views.logout_view, name="logout"),
    path("", include("students.urls")),
    path("register/", auth_views.register_view, name="reg"),
]
