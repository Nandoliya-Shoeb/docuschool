# Online hosting — Class Room

## 1. Server setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

Create superuser (admin):

```bash
python manage.py createsuperuser
```

## 2. Environment (.env)

Copy `.env.example` → `.env` and set:

| Variable | Example |
|----------|---------|
| `DEBUG` | `False` |
| `DJANGO_SECRET_KEY` | long random string |
| `ALLOWED_HOSTS` | `myschool.pythonanywhere.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://myschool.pythonanywhere.com` |
| `EMAIL_HOST_PASSWORD` | Gmail App Password |

## 3. Run (Gunicorn)

```bash
gunicorn school_automation.wsgi:application --bind 0.0.0.0:8000
```

## 4. PythonAnywhere

- Upload project; set virtualenv; `pip install -r requirements.txt`
- WSGI file: `school_automation.wsgi:application`
- Static files: run `collectstatic`; map `/static/` to `staticfiles/` folder
- Set `.env` variables in PA "Environment variables" or upload `.env` (keep private)

## 5. After deploy

- Test login, signup OTP email, password reset
- Test PDF report (needs `static/fonts/gujarati/NotoSansGujarati-Regular.ttf`)
- Never commit `.env` or `db.sqlite3` with real data to public Git
