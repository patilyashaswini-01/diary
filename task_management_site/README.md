# Daylight Tasks

A standalone Django task-management website. It has its own user accounts, SQLite database, project settings, and task planner; it does not share the Personal Diary site's database or login.

## Run locally

From this directory in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py runserver 127.0.0.1:8001
```

Open http://127.0.0.1:8001/ and create an account. The task dashboard includes task totals, completion progress, tasks due today, and overdue totals. Use **My tasks** to create, search, filter, edit, complete, and delete tasks.

## Project layout

- `tasksite/`: standalone Django settings and URL configuration
- `planner/`: task model, forms, views, and tests
- `templates/`: sign-in, registration, dashboard, and task pages
- `db.sqlite3`: standalone local database created by migrations

Run the standalone project's tests with `python manage.py test planner`.
