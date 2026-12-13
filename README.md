# Mini Task / Ticket Tracker API

A full-stack learning project built from the Class 5 starter repository. It uses FastAPI, SQLite, Pydantic, Streamlit and pytest.

## Features

- Create tickets (`POST /tickets`) and list saved tickets (`GET /tickets`).
- Update a ticket's status and/or priority (`PATCH /tickets/{ticket_id}`).
- Return `404` when an update or delete targets a missing ticket.
- Validate title, priority and status with Pydantic (`422` for invalid input).
- Filter tickets using `GET /tickets?status=done&priority=high`.
- Streamlit interface for creating, viewing, filtering, updating and deleting tickets.
- SQLite persistence; tickets remain after the API restarts.
- Automated tests use pytest's `tmp_path`, so they do not touch the real `tickets.db`.

## Project structure

```text
Ticket_Tracker_API/
├── app/
│   ├── __init__.py
│   ├── db.py
│   ├── main.py
│   └── schemas.py
├── tests/
│   └── test_tickets.py
├── ui/
│   └── streamlit_app.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Windows PowerShell setup

Run these commands from the project root (the folder containing `requirements.txt`):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, run this once in the current terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Run the backend

Open terminal 1 in the project root:

```powershell
.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

- API base: http://127.0.0.1:8000
- Swagger documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Run the Streamlit frontend

Keep the API running. Open terminal 2 in the same project root:

```powershell
.venv\Scripts\Activate.ps1
streamlit run ui/streamlit_app.py
```

Streamlit normally opens at http://localhost:8501.

## Run tests

From the project root:

```powershell
pytest -v
```

All tests should pass. Each test uses its own temporary SQLite database through `tmp_path`.

## API examples

Create:

```http
POST /tickets
Content-Type: application/json

{
  "title": "Prepare demo",
  "description": "Test the complete application",
  "priority": "high"
}
```

Update status and priority:

```http
PATCH /tickets/1
Content-Type: application/json

{
  "status": "in_progress",
  "priority": "medium"
}
```

Filter:

```http
GET /tickets?status=done&priority=high
```

Delete:

```http
DELETE /tickets/1
```

Valid priorities: `low`, `medium`, `high`.

Valid statuses: `open`, `in_progress`, `done`.

## Git and submission

The `.gitignore` excludes `.venv/`, `.env`, SQLite database files and Python cache files. Do not commit secrets or your local database.

Example:

```powershell
git init -b main
git add .
git commit -m "Build Mini Ticket Tracker API and UI"
git remote add origin https://github.com/YOUR_USERNAME/mini-ticket-tracker-api.git
git push -u origin main
```

For the assignment ZIP, include `app/`, `ui/`, `tests/`, `requirements.txt`, `.env.example`, `.gitignore` and `README.md`. Exclude `.venv/`, `.env`, `*.db` and `__pycache__/`.

## Acknowledgement

The initial starter structure was provided for the NED AI Engineering Bootcamp Class 5 assignment. The implementation in this repository completes and extends that starter.

Starter repository: https://github.com/ZafarAli110/ned-ai-bootcamp/tree/main/week1/day2/08_class5_starter_repo
