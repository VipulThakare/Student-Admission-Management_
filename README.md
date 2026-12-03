# Student Admission Management API

REST API for managing student admissions built with FastAPI, Pydantic, SQLAlchemy, and SQLite.

## Tech Stack

- Python 3.12+
- FastAPI & Uvicorn
- SQLAlchemy ORM (SQLite)
- Pydantic v2 (`email-validator`)

## Project Structure

- `app/main.py` - FastAPI app setup, lifespan, and health endpoint
- `app/config.py` - App and database settings
- `app/database.py` - SQLite engine, `SessionLocal`, and `get_db` dependency
- `app/models.py` - `Student` SQLAlchemy model
- `app/schemas.py` - Pydantic request/response schemas and validators
- `app/crud.py` - Database queries and statistics aggregation
- `app/exceptions.py` - Custom exceptions and JSON error handlers
- `app/routers/students.py` - `/students` routes
- `postman/Student_Admission_API.postman_collection.json` - Postman test collection

## Setup & Run

### 1. Clone the repository

```bash
git clone https://github.com/VipulThakare/Student-Admission-Management_.git
cd Student-Admission-Management_
```

### 2. Create and activate virtual environment

Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the server

```bash
uvicorn app.main:app --reload
```

Open Swagger UI at `http://127.0.0.1:8000/docs` or check `http://127.0.0.1:8000/health`.

## Endpoints

| Method | Path | Status Codes | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | `200` | Health check |
| `POST` | `/students` | `201`, `409`, `422` | Create a student |
| `GET` | `/students` | `200`, `422` | List students (optional `year`, `skip`, `limit`) |
| `GET` | `/students/statistics` | `200` | Total count and per-year breakdown |
| `GET` | `/students/{id}` | `200`, `404`, `422` | Get student by ID |
| `PUT` | `/students/{id}` | `200`, `404`, `409`, `422` | Update student by ID |
| `DELETE` | `/students/{id}` | `200`, `404`, `422` | Delete student by ID |

## Validation Rules

- `name`: Required, trimmed, cannot be blank.
- `email`: Valid email, normalized to lowercase, must be unique.
- `phone`: Stored as a string, must be 10 digits (`0-9` only).
- `year`: Integer between `1` and `4`.

## Postman Testing

Import `postman/Student_Admission_API.postman_collection.json` into Postman and run it with Collection Runner against `http://127.0.0.1:8000`.
