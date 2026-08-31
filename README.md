# Lightex Cargo — Django full-stack website

Production-minded starter for **lightexcargo.com** with a premium international freight frontend, Django backend, staff admin, customer accounts, shipment tracking and quote management.

## Included

- Responsive dark/blue corporate frontend based on the approved Lightex Cargo concept
- Homepage, services, service details, routes, China → Azerbaijan landing page, tracking, quote, about and contact
- Customer registration/login and dashboard
- Public tracking by Lightex reference / AWB / BL
- Quote request workflow and reference numbers
- Contact message workflow
- Django admin for shipments, tracking events, quotes, services, trade routes and messages
- Custom staff operations dashboard at `/control/` with live operational counters and recent activity
- SEO metadata, canonical tags, `robots.txt`, XML sitemap and social metadata
- English-first structure with Django i18n configured for EN/AZ/RU
- PostgreSQL-ready production configuration, WhiteNoise static files, Gunicorn, Docker and Render config
- Basic automated tests and GitHub Actions CI

## Local setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

Admin: `http://127.0.0.1:8000/admin/`

Staff operations dashboard: `http://127.0.0.1:8000/control/`

## Demo data

`python manage.py seed_demo` creates default services, popular routes, a demo customer and one sample shipment.

Demo customer:

- email/username: `demo@lightexcargo.com`
- password: `DemoCargo2026!`
- sample tracking: `LX2026000001`

**Change/remove demo credentials before production.**

## Production checklist

1. Set `DEBUG=False`.
2. Set a strong `SECRET_KEY`.
3. Set PostgreSQL `DATABASE_URL`.
4. Configure `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.
5. Create a superuser.
6. Replace demo office/contact details with your verified business details.
7. Connect SMTP/email provider in `settings.py` when ready.
8. Connect real carrier tracking APIs only after credentials/contracts are available.
9. Point `lightexcargo.com` DNS to the deployment platform.

## Recommended GitHub flow

Create an empty repository named `lightexcargo`, upload this project, then deploy the repository on Render. The included `render.yaml` handles the web service and PostgreSQL database configuration.

## Render 500 fix (2026-08-31)
- Fixed Django template inheritance order in six templates: `{% extends %}` is now the first template tag, with `{% load static %}` immediately after it.
- Docker startup now runs `python manage.py migrate --noinput` before Gunicorn so a Docker-based Render service cannot start against an unmigrated database.
- Python-runtime Render deployments continue to run migrations from `build.sh`.
