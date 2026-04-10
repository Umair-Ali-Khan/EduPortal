# Student Records Dashboard — Django

A full-featured student records dashboard built with Django.

## Features
- Dashboard with stat cards (total, average, passing, at-risk)
- Searchable & filterable table (name, ID, email / department / grade)
- Sortable columns (name, department, score, year)
- Paginated results (8 per page)
- Student detail view
- Add / Edit / Delete students
- Django Admin support
- Seeded sample data (24 students, 5 departments)

## Setup

```bash
# 1. Install dependencies
pip install django

# 2. Apply migrations
python manage.py migrate

# 3. Seed sample data
python manage.py seed_data

# 4. (Optional) Create admin user
python manage.py createsuperuser

# 5. Run the server
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

Admin panel: http://127.0.0.1:8000/admin/

## Project Structure
```
student_portal/
├── student_portal/        # Project settings & URLs
├── students/
│   ├── models.py          # Student, Department models
│   ├── views.py           # Dashboard, CRUD views
│   ├── forms.py           # StudentForm
│   ├── urls.py            # URL routes
│   ├── admin.py           # Admin registration
│   ├── templates/students/
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── detail.html
│   │   ├── form.html
│   │   └── confirm_delete.html
│   ├── static/students/css/
│   │   └── style.css
│   └── management/commands/
│       └── seed_data.py
└── manage.py
```

## URL Routes
| URL | View |
|-----|------|
| `/` | Dashboard |
| `/student/<id>/` | Detail |
| `/student/add/` | Add student |
| `/student/<id>/edit/` | Edit student |
| `/student/<id>/delete/` | Delete student |
