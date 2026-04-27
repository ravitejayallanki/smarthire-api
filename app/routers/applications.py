from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.application import Application, ApplicationStatus
from app.models.job import Job, JobStatus
from app.models.user import User
from app.schemas.schemas import ApplicationCreate, ApplicationOut
from typing import List

router = APIRouter()


@router.post("/{job_id}/apply", response_model=ApplicationOut, status_code=status.HTTP_201_CREATED)
def apply_to_job(
    job_id: int,
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("candidate")),
):
    """Apply to a job. Candidates only."""
    job = db.query(Job).filter(Job.id == job_id, Job.status == JobStatus.open).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found or already closed")

    already_applied = db.query(Application).filter(
        Application.job_id == job_id,
        Application.candidate_id == current_user.id,
    ).first()
    if already_applied:
        raise HTTPException(status_code=400, detail="You have already applied to this job")

    application = Application(
        job_id=job_id,
        candidate_id=current_user.id,
        cover_letter=payload.cover_letter,
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.get("/my-applications", response_model=List[ApplicationOut])
def my_applications(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("candidate")),
):
    """Get all applications submitted by the current candidate."""
    return db.query(Application).filter(Application.candidate_id == current_user.id).all()


@router.get("/job/{job_id}", response_model=List[ApplicationOut])
def applications_for_job(
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("recruiter")),
):
    """Get all applications for a job. Only the recruiter who posted it can view."""
    job = db.query(Job).filter(Job.id == job_id, Job.recruiter_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found or access denied")

    return db.query(Application).filter(Application.job_id == job_id).all()


@router.patch("/{application_id}/status", response_model=ApplicationOut)
def update_application_status(
    application_id: int,
    new_status: ApplicationStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("recruiter")),
):
    """Update application status (reviewed / accepted / rejected). Recruiters only."""
    application = db.query(Application).filter(Application.id == application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    job = db.query(Job).filter(Job.id == application.job_id, Job.recruiter_id == current_user.id).first()
    if not job:
        raise HTTPException(status_code=403, detail="You don't own this job posting")

    application.status = new_status
    db.commit()
    db.refresh(application)
    return application
