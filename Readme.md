
# School Portal

Author : Diba Ataei

A school management system built with Django REST Framework, JWT authentication
and a plain HTML/JavaScript client. Three roles (student, teacher, principal)
see and change different data.

## Setup


python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Run the web client in a second terminal:

```
cd frontend
python -m http.server 5500
```

Open http://127.0.0.1:5500

Create a teacher or principal: log in to /admin/ with the superuser, add a
Profile for a user and set its role (or use POST /api/staff/ as a principal).

## Roles

| Role | Can do |
|---|---|
| student | register, view courses, enroll, see own enrollments, exams of own courses and own grades |
| teacher | create courses, exams and grades; edit or delete only items of own courses; see all students |
| principal | everything, plus create teachers and principals |

## API

| Endpoint | Description |
|---|---|
| POST /api/register/ | Student sign-up |
| POST /api/token/ and /api/token/refresh/ | JWT login and refresh |
| GET /api/me/ | Current user and role |
| POST /api/staff/ | Create teacher or principal (principal only) |
| /api/courses/, /api/enrollments/, /api/exams/, /api/grades/ | CRUD with role-based permissions |
| /api/students/, /api/profiles/ | Read for all roles (filtered), write for principal |

## Tests

```
python manage.py test