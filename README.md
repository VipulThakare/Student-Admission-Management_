# Student Admission Management REST API

A clean, layered **Student Admission Management REST API** built with **Python 3.12+**, **FastAPI**, **Pydantic**, **SQLAlchemy ORM**, and **SQLite**.

## Tech Stack

- **Python**: 3.12+
- **Web Framework**: FastAPI
- **ASGI Server**: Uvicorn
- **ORM**: SQLAlchemy 2.x
- **Validation & Serialization**: Pydantic v2 + `email-validator`
- **Database**: SQLite (`students.db`)

## Project Structure

```text
.
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app instance, lifespan, router & error handlers
│   ├── config.py            # Environment-configurable settings (DATABASE_URL, etc.)
│   ├── database.py          # SQLite engine, SessionLocal, Base, init_db(), get_db()
│   ├── models.py            # SQLAlchemy ORM Student model
│   ├── schemas.py           # Pydantic request/response schemas and validators
│   ├── crud.py              # Single-responsibility DB operations & statistics query
│   ├── exceptions.py        # Domain exceptions & centralized JSON error handlers
│   └── routers/
│       ├── __init__.py
│       └── students.py      # /students endpoints and HTTP status codes
├── postman/
│   └── Student_Admission_API.postman_collection.json
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup & Run Guide

### 1. Clone the Repository

```bash
git clone https://github.com/VipulThakare/student-admission-api.git
cd student-admission-api
```

### 2. Create and Activate Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the API Server

```bash
uvicorn app.main:app --reload
```

Once running:
- Swagger UI (interactive docs): `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Health Check: `http://127.0.0.1:8000/health`

## API Endpoints

| Method | Endpoint | Success Status | Error Statuses | Description |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/health` | `200 OK` | - | Liveness check |
| `POST` | `/students` | `201 Created` | `409`, `422` | Create a new student record |
| `GET` | `/students` | `200 OK` | `422` | List students (optional `year`, `skip`, `limit`) |
| `GET` | `/students/statistics` | `200 OK` | - | Admission summary & per-year breakdown |
| `GET` | `/students/{id}` | `200 OK` | `404`, `422` | Fetch a single student by ID |
| `PUT` | `/students/{id}` | `200 OK` | `404`, `409`, `422` | Replace an existing student record |
| `DELETE` | `/students/{id}` | `200 OK` | `404`, `422` | Delete a student record |

### Validation Rules

- `name`: Required string, trimmed of leading/trailing whitespace, cannot be blank.
- `email`: Valid email format (`EmailStr`), normalized to lowercase, unique across all students.
- `phone`: Stored as a string, must be **exact 10 ASCII digits** (`0-9` only).
- `year`: Integer between **1 and 4** inclusive (`bool` values rejected).

### Consistent Error Format

All domain, validation, conflict, and unexpected server errors return a predictable JSON shape:

```json
{
  "error": "not_found",
  "message": "Student with id 99 was not found.",
  "details": null
}
```

## Architecture & Request Flow

```text
Client Request
   │
   ▼
Router (app/routers/students.py)     --> Parses path/query params & injects get_db()
   │
   ▼
Pydantic Schema (app/schemas.py)     --> Validates & normalizes request payload
   │
   ▼
CRUD Layer (app/crud.py)             --> Enforces uniqueness & runs SQLAlchemy queries
   │
   ▼
ORM + SQLite (app/models.py)         --> Persists/fetches rows with DB constraints
   │
   ▼
Response Schema / Exception Handler  --> Returns clean JSON response or mapped HTTP error
```

## Design Trade-offs

1. **Separated ORM (`models.py`) and Pydantic (`schemas.py`)**: Keeps database persistence independent from API contracts, avoids leaking internal fields, and allows distinct input (`StudentCreate`/`StudentUpdate`) vs. output (`StudentResponse`) shapes.
2. **Email uniqueness enforced in both CRUD and SQLite**: Application-level checks yield friendly `409 Conflict` errors (`DuplicateEmailError`), while the SQLAlchemy `unique=True` index acts as a race-condition safety net.
3. **Static route `/students/statistics` registered above `/students/{student_id}`**: Prevents FastAPI from attempting to parse `"statistics"` as an integer `student_id`.
4. **Database `phone` stored as `String(10)`**: Preserves leading zeros and avoids numeric overflow or accidental arithmetic formatting.
5. **`PUT` full replacement semantics**: Chosen for clarity in CRUD interviews; a partial update (`PATCH`) can easily be added later with an optional-fields `StudentPatch` schema.
6. **`DELETE` returns `200 OK` with confirmation JSON**: Gives beginner clients and Postman users immediate visible confirmation of the deleted ID (an alternative is `204 No Content` with an empty body).

## Testing with Postman

Import `postman/Student_Admission_API.postman_collection.json` into Postman and run the collection sequentially using **Collection Runner** (or request by request). Each request includes automated status and payload assertions.
