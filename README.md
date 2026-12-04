# GearShare

Neighbourhood tool & equipment lending platform built with Django and Django REST Framework.

> 🚧 Work in progress.

## Apps
| App | Responsibility |
|---|---|
| accounts | registration, login, profiles, user groups |
| catalog | items, categories, tags |
| loans | borrow requests and their lifecycle |
| reviews | ratings after a loan |
| api | REST API (DRF) |
| common | shared pages, template tags, mixins |

## Tech stack & libraries
| Library | Used for |
|---|---|
| Django 6.0 | web framework |
| djangorestframework | REST API |
| drf-spectacular | API docs (Swagger / OpenAPI) |
| django-filter | filtering in pages and API |
| psycopg (binary) | PostgreSQL driver |
| dj-database-url | database config from `DATABASE_URL` on the host |
| python-decouple | reading settings from `.env` |
| celery + redis | background tasks |
| django-celery-beat | scheduled tasks |
| pillow | image uploads |
| cloudinary + django-cloudinary-storage | media files in production |
| whitenoise | static files in production |
| gunicorn | production web server |
| django-crispy-forms + crispy-bootstrap5 | Bootstrap 5 form rendering |
| django-axes | blocking repeated failed logins |

Development only (`requirements-dev.txt`): coverage (test coverage), django-debug-toolbar (query debugging), ruff (linting/formatting).

## Local setup
```bash
git clone <repo-url>
cd <repo>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt       # or requirements-dev.txt for development
cp .env.example .env   # then edit values
python manage.py migrate
python manage.py runserver
```
