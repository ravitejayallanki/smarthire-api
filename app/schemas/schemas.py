from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from app.models.user import UserRole
from app.models.job import JobStatus
from app.models.application import ApplicationStatus


# ─── Auth Schemas ────────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.candidate


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    full_name: str


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: UserRole
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Job Schemas ─────────────────────────────────────────────────────────────

class JobCreate(BaseModel):
    title: str
    description: str
    location: str
    skills_required: str
    salary_range: Optional[str] = None


class JobUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    skills_required: Optional[str] = None
    salary_range: Optional[str] = None
    status: Optional[JobStatus] = None


class JobOut(BaseModel):
    id: int
    title: str
    description: str
    location: str
    skills_required: str
    salary_range: Optional[str]
    status: JobStatus
    recruiter_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class JobListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    jobs: List[JobOut]


# ─── Application Schemas ─────────────────────────────────────────────────────

class ApplicationCreate(BaseModel):
    cover_letter: Optional[str] = None


class ApplicationOut(BaseModel):
    id: int
    job_id: int
    candidate_id: int
    cover_letter: Optional[str]
    status: ApplicationStatus
    applied_at: datetime

    class Config:
        from_attributes = True
