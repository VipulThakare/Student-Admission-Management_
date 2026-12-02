from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class StudentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120, description="Full name of the student.")
    email: EmailStr = Field(..., description="Unique student email address.")
    phone: str = Field(..., description="Exact 10-digit phone number (digits only).")
    year: int = Field(..., ge=1, le=4, description="Academic year between 1 and 4 inclusive.")

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Name must not be empty or contain only whitespace.")
        return cleaned

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: object) -> object:
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) != 10 or not cleaned.isascii() or not cleaned.isdigit():
            raise ValueError("Phone must be exactly 10 digits (0-9 only).")
        return cleaned

    @field_validator("year", mode="before")
    @classmethod
    def reject_boolean_year(cls, value: object) -> object:
        if isinstance(value, bool):
            raise ValueError("Year must be an integer between 1 and 4, not a boolean.")
        return value


class StudentCreate(StudentBase):
    pass


class StudentUpdate(StudentBase):
    pass


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    phone: str
    year: int
    created_at: datetime
    updated_at: datetime


class DeleteStudentResponse(BaseModel):
    message: str
    deleted_id: int


class StudentStatisticsResponse(BaseModel):
    total_students: int
    students_by_year: dict[int, int]
    percentage_by_year: dict[int, float]
    most_populated_year: int | None