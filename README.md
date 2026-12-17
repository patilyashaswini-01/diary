# Personal Diary

A private personal diary website with account registration and login, a protected dashboard, and a responsive lavender-and-cream interface. The dashboard includes personal task tracking with deadlines, priorities, categories, status updates, search, and filters.

## Requirements

- Python 3.10 or newer
- Windows PowerShell

## Install and run

From the project root:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py check
python manage.py runserver
```

Visit http://127.0.0.1:8000/. Register an account to see the protected dashboard.

If PowerShell prevents venv activation, run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once, then activate again. Alternatively, run `.\venv\Scripts\python.exe manage.py runserver` without activating.

## Project structure

```text
Personal_Diary/
├── manage.py
├── requirements.txt
├── .gitignore
├── README.md
├── config/                 # Django settings and ASGI/WSGI entry points
├── accounts/               # Registration, login, logout
├── diary/                  # Diary app scaffold
├── dashboard/              # Protected dashboard
├── tasks/                  # User-owned task management
├── mood/                   # Mood app scaffold
├── core/                   # Public homepage
├── templates/              # Shared and app templates
├── static/css/             # Styles
├── static/js/              # Browser interactions
├── static/images/          # Project images
├── media/profiles/         # Profile upload location
├── media/diary_images/     # Diary image upload location
└── db.sqlite3              # Created by migrations
```

## Migrations

The task manager defines a user-owned `Task` model. Apply database migrations with:

```powershell
python manage.py makemigrations
python manage.py migrate
```

The task list is available at `/tasks/`. Tasks can be created, updated, completed, and deleted from the website; users can only access their own tasks.

## Standalone task manager

The separate Daylight Tasks project is in [task_management_site](./task_management_site/). It has independent user accounts and its own SQLite database. Follow [its README](./task_management_site/README.md) to set it up and run it at http://127.0.0.1:8001/.
