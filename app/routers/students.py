"""REST API route definitions for student admission management."""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import (
    DeleteStudentResponse,
    StudentCreate,
    StudentResponse,
    StudentStatisticsResponse,
    StudentUpdate,
)

router = APIRouter(prefix="/students", tags=["Students"])


@router.post(
    "",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new student admission record",
)
def create_student(
    payload: StudentCreate,
    db: Session = Depends(get_db),
) -> StudentResponse:
    """Validate input fields, enforce unique email, and persist a new student."""
    student = crud.create_student(db, payload)
    return StudentResponse.model_validate(student)


@router.get(
    "",
    response_model=list[StudentResponse],
    status_code=status.HTTP_200_OK,
    summary="List all students",
)
def list_students(
    year: int | None = Query(
        default=None,
        ge=1,
        le=4,
        description="Optional filter for academic year (1-4).",
    ),
    skip: int = Query(default=0, ge=0, description="Number of records to skip."),
    limit: int = Query(
        default=100,
        ge=1,
        le=500,
        description="Maximum number of records to return.",
    ),
    db: Session = Depends(get_db),
) -> list[StudentResponse]:
    """Return admitted students with optional year filtering and pagination."""
    students = crud.list_students(db, year=year, skip=skip, limit=limit)
    return [StudentResponse.model_validate(student) for student in students]


# Registered above /{student_id} so '/students/statistics' is not parsed as an integer ID.
@router.get(
    "/statistics",
    response_model=StudentStatisticsResponse,
    status_code=status.HTTP_200_OK,
    summary="Get student admission statistics",
)
def get_student_statistics(
    db: Session = Depends(get_db),
) -> StudentStatisticsResponse:
    """Return total admissions, per-year breakdown (1-4), and derived metrics."""
    stats = crud.get_student_statistics(db)
    return StudentStatisticsResponse.model_validate(stats)


@router.get(
    "/{student_id}",
    response_model=StudentResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a single student by ID",
)
def get_student(
    student_id: int,
    db: Session = Depends(get_db),
) -> StudentResponse:
    """Fetch a single student record by ID or return 404 if missing."""
    student = crud.get_student_or_raise(db, student_id)
    return StudentResponse.model_validate(student)


@router.put(
    "/{student_id}",
    response_model=StudentResponse,
    status_code=status.HTTP_200_OK,
    summary="Update an existing student record",
)
def update_student(
    student_id: int,
    payload: StudentUpdate,
    db: Session = Depends(get_db),
) -> StudentResponse:
    """Replace an existing student's fields while enforcing validation and uniqueness."""
    student = crud.update_student(db, student_id, payload)
    return StudentResponse.model_validate(student)


@router.delete(
    "/{student_id}",
    response_model=DeleteStudentResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete a student record by ID",
)
def delete_student(
    student_id: int,
    db: Session = Depends(get_db),
) -> DeleteStudentResponse:
    """Delete a student by ID and return a confirmation payload."""
    deleted_id = crud.delete_student(db, student_id)
    return DeleteStudentResponse(
        message="Student deleted successfully.",
        deleted_id=deleted_id,
    )
