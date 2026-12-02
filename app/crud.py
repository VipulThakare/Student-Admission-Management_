from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.exceptions import DuplicateEmailError, StudentNotFoundError
from app.models import Student
from app.schemas import StudentCreate, StudentUpdate

VALID_ACADEMIC_YEARS = (1, 2, 3, 4)


def get_student_by_id(db: Session, student_id: int) -> Student | None:
    return db.get(Student, student_id)


def get_student_by_email(db: Session, email: str) -> Student | None:
    stmt = select(Student).where(Student.email == email)
    return db.execute(stmt).scalar_one_or_none()


def get_student_or_raise(db: Session, student_id: int) -> Student:
    student = get_student_by_id(db, student_id)
    if student is None:
        raise StudentNotFoundError(student_id)
    return student


def _ensure_unique_email(
    db: Session,
    email: str,
    exclude_student_id: int | None = None,
) -> None:
    existing = get_student_by_email(db, email)
    if existing is not None and existing.id != exclude_student_id:
        raise DuplicateEmailError(email)


def list_students(
    db: Session,
    year: int | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Student]:
    stmt = select(Student).order_by(Student.id)
    if year is not None:
        stmt = stmt.where(Student.year == year)
    stmt = stmt.offset(skip).limit(limit)
    return list(db.execute(stmt).scalars().all())


def create_student(db: Session, payload: StudentCreate) -> Student:
    _ensure_unique_email(db, payload.email)

    student = Student(
        name=payload.name,
        email=payload.email,
        phone=payload.phone,
        year=payload.year,
    )
    db.add(student)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        # Handle race conditions where a concurrent request inserted the same email.
        if get_student_by_email(db, payload.email) is not None:
            raise DuplicateEmailError(payload.email) from exc
        raise

    db.refresh(student)
    return student


def update_student(
    db: Session,
    student_id: int,
    payload: StudentUpdate,
) -> Student:
    student = get_student_or_raise(db, student_id)
    _ensure_unique_email(db, payload.email, exclude_student_id=student_id)

    student.name = payload.name
    student.email = payload.email
    student.phone = payload.phone
    student.year = payload.year

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        existing = get_student_by_email(db, payload.email)
        if existing is not None and existing.id != student_id:
            raise DuplicateEmailError(payload.email) from exc
        raise

    db.refresh(student)
    return student


def delete_student(db: Session, student_id: int) -> int:
    student = get_student_or_raise(db, student_id)
    db.delete(student)
    db.commit()
    return student_id


def get_student_statistics(db: Session) -> dict[str, object]:
    stmt = select(Student.year, func.count(Student.id)).group_by(Student.year)
    rows = db.execute(stmt).all()

    students_by_year = {year: 0 for year in VALID_ACADEMIC_YEARS}
    for year, count in rows:
        if year in students_by_year:
            students_by_year[year] = int(count)

    total_students = sum(students_by_year.values())
    percentage_by_year = {
        year: round((count / total_students) * 100, 2) if total_students > 0 else 0.0
        for year, count in students_by_year.items()
    }
    most_populated_year = (
        max(students_by_year, key=lambda yr: students_by_year[yr])
        if total_students > 0
        else None
    )

    return {
        "total_students": total_students,
        "students_by_year": students_by_year,
        "percentage_by_year": percentage_by_year,
        "most_populated_year": most_populated_year,
    }