# GearShare

**Borrow tools from your neighbours instead of buying them.**

GearShare is a neighbourhood tool-lending platform built with Django and Django REST Framework.
Members list the tools they own (drills, ladders, tents, pressure washers…), other members request
to borrow them for specific dates, owners approve or decline, and borrowers leave a review after the
tool is returned.

🌐 **Live demo:** https://gearshare-g8md.onrender.com
📘 **API docs (Swagger):** https://gearshare-g8md.onrender.com/api/docs/

> The live site runs on Render's free plan, so the first request after a period of inactivity
> can take up to a minute while the server wakes up.

---

## Contents
1. [Features](#features)
2. [Demo accounts](#demo-accounts)
3. [Project structure](#project-structure)
4. [Data model](#data-model)
5. [Tech stack](#tech-stack)
6. [Local setup](#local-setup)
7. [Environment variables](#environment-variables)
8. [Background tasks (Celery)](#background-tasks-celery)
9. [REST API](#rest-api)
10. [Running the tests](#running-the-tests)
11. [Deployment](#deployment)

---

## Features

### Public (no login needed)
- Home page, browse all tools with **search** (title, description, category, tag) and **pagination**
- Tool detail page with photo, condition, deposit, tags, owner, **average rating** and reviews
- Public user profiles
- Registration and login
- Custom **404 / 403 / 500** error pages

### For logged-in members
- **Tools (full CRUD):** add, edit and delete your own tools, with photo upload and size validation;
  “My tools” page
- **Loan requests (full CRUD):** request a tool for a date range, change the dates while pending,
  cancel; owners **approve / decline / mark as returned** from the request page
  - Dates are validated: no past start dates, end after start, can't borrow your own tool,
    no overlapping approved loans
  - “My loans” and “Requests for my tools” pages (with a status filter); the navbar shows a badge
    with the number of pending requests
- **Reviews (full CRUD):** after a loan is returned the borrower can rate (1–5 ★) and comment,
  then edit or delete the review; “My reviews” page
- **Favourites:** save tools with the heart button and see them on “My favourites”
- **Profile:** edit name, phone, city, bio and avatar (username and email are read-only)
- Every delete/cancel action has a **confirmation page**
- Tools show **Available / On loan / Unavailable**, and the tool page lists its booked dates
- **Login protection:** 5 wrong passwords lock that username for 30 minutes

### Roles and permissions
| Group | Who | Can do |
|---|---|---|
| **Members** | every registered user (added automatically) | manage only their own tools, requests and reviews |
| **Moderators** | trusted users (staff) | edit/delete **any** tool or review, access the admin panel |
| Superuser | site admin | everything |

Groups and their permissions are created by a **data migration**, so they exist right after `migrate`.
Non-owners get **403** when they try to edit someone else's content.

### Extras
- REST API with Swagger docs, token auth, filtering, ordering and throttling
- Celery background emails and a scheduled daily reminder (Celery Beat)
- Custom template filter `|stars` and custom template tag `{% pending_requests_count %}`
- Service layer for loan actions (`LoanService`) with a custom exception (`LoanActionError`)
- Responsive Bootstrap 5 layout

---

## Demo accounts

Use these on the live site to try every role:

| Role | Username | Password |
|---|---|--------|
| Member | `maria` | `123maria123` |
| Moderator (staff) | `moderator` | `123mod123` |
| Admin | `admin` |        |

You can also register a new account at any time – it is added to the **Members** group automatically.

---

## Project structure

```
gearshare/
├── config/          # settings, root URLs, Celery app, WSGI/ASGI
├── common/          # home page, shared mixins, template tags, base model
├── accounts/        # custom user, profile, registration/login, groups
├── catalog/         # tools (items), categories, tags, favourites
├── loans/           # loan requests, service layer, Celery tasks
├── reviews/         # ratings and comments after a loan
├── api/             # DRF serializers, viewsets, permissions, router
├── templates/       # base.html, partials and one folder per app
├── static/css/      # site styles
├── build.sh         # build script used by Render
└── requirements.txt
```

| App | Responsibility |
|---|---|
| `common` | home page, `TimeStampedModel` (abstract base), `OwnerOrModeratorRequiredMixin`, template tags |
| `accounts` | `AppUser` (custom user), `Profile` (auto-created by a signal), auth views, groups migration |
| `catalog` | `Item`, `Category`, `Tag`, item CRUD, search, favourites |
| `loans` | `LoanRequest`, `LoanService`, request/approve/decline/return/cancel, email tasks |
| `reviews` | `Review`, review CRUD |
| `api` | REST endpoints for items and loans |

---

## Data model

```
AppUser 1───1 Profile
AppUser 1───* Item *───1 Category
               Item *───* Tag
AppUser *───* Item            (favourites)
AppUser 1───* LoanRequest *───1 Item
LoanRequest 1───1 Review *───1 AppUser (author)
```

- **AppUser** – custom user with unique email and validated phone number
- **Profile** – bio, city, avatar (image size validated)
- **Item** – title, description, condition (new / good / used / worn), deposit, photo, availability
- **Category**, **Tag** – unique names; categories have a slug
- **LoanRequest** – item, borrower, start/end date, status
  (pending / approved / declined / returned / cancelled), message;
  database `CheckConstraint` makes sure the end date is not before the start date
- **Review** – one per loan (`OneToOneField`), rating 1–5 (validators + `CheckConstraint`), comment

---

## Tech stack

| Library | Used for |
|---|---|
| Django 6.0 | web framework |
| PostgreSQL + psycopg 3 | database |
| djangorestframework | REST API |
| drf-spectacular | OpenAPI schema and Swagger UI |
| django-filter | API filtering |
| celery + redis | background tasks |
| django-celery-beat | scheduled tasks stored in the database |
| django-crispy-forms + crispy-bootstrap5 | Bootstrap 5 form rendering |
| Bootstrap 5 + Bootstrap Icons (CDN) | layout and icons |
| pillow | image uploads |
| python-decouple | settings from `.env` |
| dj-database-url | database config from `DATABASE_URL` in production |
| django-axes | locks a login after 5 wrong passwords (30 minutes) |
| whitenoise | serving static files in production |
| gunicorn | production web server |

Development only (`requirements-dev.txt`): coverage, django-debug-toolbar, ruff.

---

## Local setup

**Requirements:** Python 3.13, PostgreSQL 14+, (optional) Redis for real background tasks.

```bash
# 1. Get the code
git clone https://github.com/denkata1q/gearshare.git
cd gearshare

# 2. Virtual environment and dependencies
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Create the database (in psql or pgAdmin)
#    CREATE DATABASE gearshare;

# 4. Settings
cp .env.example .env               # then set SECRET_KEY and your DB_* values

# 5. Tables, groups and an admin account
python manage.py migrate
python manage.py createsuperuser

# 6. Run
python manage.py runserver
```

Open http://127.0.0.1:8000. The project works **without Redis**: by default Celery tasks run
immediately inside Django and emails are printed in the terminal.

**In PyCharm:** open the folder, set the interpreter to `.venv/bin/python`, then run the
`runserver` command from the terminal or a Django run configuration.

---

## Environment variables

All settings are read from `.env` (see `.env.example`).

| Variable | Example | Meaning |
|---|---|---|
| `SECRET_KEY` | `change-me` | Django secret key – use a long random value |
| `DEBUG` | `True` | `True` locally, `False` in production |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost` | comma-separated host names |
| `DB_NAME` | `gearshare` | PostgreSQL database name |
| `DB_USER` | `postgres` | PostgreSQL user |
| `DB_PASSWORD` | `postgres` | PostgreSQL password |
| `DB_HOST` | `127.0.0.1` | PostgreSQL host |
| `DB_PORT` | `5432` | PostgreSQL port |
| `REDIS_URL` | `redis://127.0.0.1:6379/0` | Celery broker |
| `CELERY_TASK_ALWAYS_EAGER` | `True` | `True` = run tasks immediately (no worker needed) |
| `EMAIL_BACKEND` | `django.core.mail.backends.console.EmailBackend` | where emails go (console by default) |
| `DATABASE_URL` | *(empty)* | production only – overrides the `DB_*` values |
| `CSRF_TRUSTED_ORIGINS` | *(empty)* | production only – e.g. `https://your-site.onrender.com` |

When `DEBUG=False`, HTTPS redirect, secure cookies and the proxy SSL header are switched on automatically.

---

## Background tasks (Celery)

| Task | Trigger | What it does |
|---|---|---|
| `notify_owner_new_request` | a borrow request is created | emails the tool owner |
| `notify_borrower_status_change` | a request is approved or declined | emails the borrower |
| `send_return_reminders` | **every day at 08:00** (Celery Beat) | emails borrowers whose loan ends tomorrow |

The email tasks retry automatically up to 3 times (with back-off) on SMTP/network errors and log what they do.
Tasks are queued with `transaction.on_commit`, so they only run after the data is saved.

**Run in real background mode:**
1. Start Redis (`brew services start redis`, or `docker run -p 6379:6379 redis`)
2. Set `CELERY_TASK_ALWAYS_EAGER=False` in `.env`
3. In two extra terminals:
   ```bash
   celery -A config worker -l info
   celery -A config beat -l info
   ```

The beat schedule is stored in the database and visible in the admin under **Periodic Tasks**.

---

## REST API

Base URL: `/api/` · Interactive docs: `/api/docs/` · Schema: `/api/schema/`

| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/api/items/` | everyone | list tools (paginated, 10 per page) |
| GET | `/api/items/<id>/` | everyone | tool detail with average rating |
| POST | `/api/items/` | logged in | create a tool (owner = current user) |
| PUT / PATCH / DELETE | `/api/items/<id>/` | owner or moderator | update / delete a tool |
| GET | `/api/loans/` | logged in | your loans (as borrower or as owner) |
| GET | `/api/loans/<id>/` | borrower or owner | loan detail |
| POST | `/api/loans/<id>/approve/` | tool owner | approve a pending request |
| POST | `/api/token/` | everyone | get an auth token (`username`, `password`) |

**Query parameters for `/api/items/`:**
`?search=drill` · `?category=1` · `?condition=good` · `?is_available=true` ·
`?ordering=-deposit` (also `created_at`, `avg_rating`) · `?page=2`

**Authentication:** session (browser) or token – send `Authorization: Token <your-token>`.
**Throttling:** 100 requests/hour for anonymous users, 1000/hour for logged-in users.

---

## Running the tests

```bash
python manage.py test
```

18 tests cover models (date rules, own item, overlapping loans, on-loan status), forms (duplicate email), login lockout,
views and permissions (login redirect, owner/moderator rights, review rules), the API,
the `stars` template filter, the user signal and groups, and the Celery email task.

---

## Deployment

The app is deployed on **Render** (free web service + free PostgreSQL).

- **Build command:** `./build.sh` – installs packages, collects static files, runs migrations and
  creates the superuser from `DJANGO_SUPERUSER_*` environment variables
- **Start command:** `gunicorn config.wsgi:application`
- **Environment:** `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `CSRF_TRUSTED_ORIGINS`,
  `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD`
- Static files are served by WhiteNoise.
- The free plan has no background worker, so Celery runs in eager mode and emails are written to the logs.

**Known limitations of the free plan:** uploaded photos are stored on the server's disk and are lost
when the service restarts or redeploys; the server sleeps after 15 minutes without traffic.
