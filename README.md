# HORIZON Events

Django application to create, consult, modify and delete school events, with a MySQL database and poster upload.

Requirements: Python 3.10 or newer, XAMPP (Apache + MySQL).

## 1. Create the database

1. Open the XAMPP Control Panel and start **Apache** and **MySQL**.
2. Open http://localhost/phpmyadmin
3. On the home page, open the **Import** tab, choose `database/events_db.sql` and confirm.
   This creates `events_db` with its tables, six sample events and an administrator.

To start with an empty database instead, create a database named `events_db`
(collation `utf8mb4_general_ci`) in phpMyAdmin and skip the import.

## 2. Install the project

Open a terminal in the `event_project` folder (the one that contains `manage.py`).

Windows:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

macOS / Linux:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

## 3. Run it

    python manage.py migrate
    python manage.py runserver

Site: http://127.0.0.1:8000/  
Administration: http://127.0.0.1:8000/admin/

The imported database has the account `admin` with the password `Horizon2026!`.
With an empty database, create one with `python manage.py createsuperuser`.

## Database connection

The settings are in `config/settings.py` (`DATABASES`). They match XAMPP by default:
host `127.0.0.1`, port `3306`, user `root`, empty password.
If your MySQL uses another port or password, change the values there.

## Tests

    python manage.py test

The tests use a temporary database and do not change your events.
