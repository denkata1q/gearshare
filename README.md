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

## Local setup
```bash
git clone <repo-url>
cd <repo>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then edit values
python manage.py migrate
python manage.py runserver
```
