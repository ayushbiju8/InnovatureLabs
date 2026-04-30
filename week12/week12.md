# E-Commerce Project Overview & Render Deployment Guide

This document is designed to provide comprehensive context to an AI agent assisting with the deployment of this Django application to Render.

## 1. Project Context
This is a robust E-commerce backend built using **Django** and **Django Rest Framework (DRF)**. It provides API endpoints for managing products, cart items, user authentication (via JWT), and currency conversion.

## 2. Folder Structure
The codebase follows a standard Django structure, encapsulated within the `week12` directory:

```text
week12/
├── requirements.txt            # Python dependencies (Django, DRF, PyJWT, etc.)
├── venv/                       # Local Python virtual environment
└── ecommerce_project/          # Django project root (where manage.py lives)
    ├── manage.py               # Django's command-line utility
    ├── db.sqlite3              # Local SQLite database
    ├── media/                  # Uploaded media files (e.g. product images)
    ├── htmlcov/ & .coverage    # Test coverage reports
    │
    ├── ecommerce_project/      # Main Configuration Directory
    │   ├── settings.py         # Core Django settings
    │   ├── urls.py             # Main URL routing
    │   ├── wsgi.py             # WSGI entry-point (critical for Render deployment)
    │   └── asgi.py             # ASGI entry-point
    │
    └── ecommerce_app/          # Primary Application Directory
        ├── models.py           # Database schemas (Product, CartItem, etc.)
        ├── views.py            # API ViewSets and logic
        ├── serializers.py      # DRF serializers for API serialization/validation
        ├── urls.py             # App-level routing
        ├── admin.py            # Django admin registrations
        ├── utils.py            # Helper functions (e.g., external API integrations)
        ├── tests/              # Comprehensive test suites
        ├── management/         # Custom management commands
        └── migrations/         # Database migration history
```

## 3. How to Run Locally

If you need to test the application locally before deploying, follow these steps:

1. **Activate Virtual Environment**:
   ```powershell
   # On Windows
   .\venv\Scripts\activate
   ```
2. **Install Dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```
3. **Navigate to the Project Root**:
   ```powershell
   cd ecommerce_project
   ```
4. **Run Migrations** (if DB needs initialization):
   ```powershell
   python manage.py migrate
   ```
5. **Start the Development Server**:
   ```powershell
   python manage.py runserver
   ```
   The local server will run on `http://127.0.0.1:8000/`.

## 4. Render Deployment Configurations

This project has been fully configured and is ready for production deployment on Render. 

### Web Server & Commands
- **Web Server:** `gunicorn` is installed.
- **Build Command:** 
  ```bash
  pip install -r requirements.txt && cd ecommerce_project && python manage.py collectstatic --noinput && python manage.py migrate
  ```
- **Start Command:**
  ```bash
  cd ecommerce_project && gunicorn ecommerce_project.wsgi:application
  ```

### Static Files
- **WhiteNoise** is configured as middleware.
- **Storage Backend:** `CompressedManifestStaticFilesStorage` is enabled to compress and serve static files efficiently.

### Database
- The project is configured to connect to PostgreSQL via `dj-database-url`.
- **Safety Check:** If `DATABASE_URL` is missing from the environment, the application will safely raise a `ValueError` and crash immediately on boot instead of silently falling back to SQLite.

### Environment Variables
You MUST set the following Environment Variables in your Render Web Service dashboard before deploying:
- `SECRET_KEY`: Your production secret key. (App will crash with `ValueError` if missing).
- `DEBUG`: Set to `False`.
- `ALLOWED_HOSTS`: Set to your Render URL (e.g., `your-app-name.onrender.com`).
- `DATABASE_URL`: Automatically provided by Render if you link a PostgreSQL database.

This project utilizes a strict "fail-fast" security approach in `settings.py` so you can deploy with confidence!
