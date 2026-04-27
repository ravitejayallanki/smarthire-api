import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import Base, get_db

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
Base.metadata.create_all(bind=engine)
client = TestClient(app)


# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def recruiter_token():
    client.post("/api/auth/register", json={
        "full_name": "Test Recruiter",
        "email": "recruiter@test.com",
        "password": "password123",
        "role": "recruiter",
    })
    response = client.post("/api/auth/login", json={
        "email": "recruiter@test.com",
        "password": "password123",
    })
    return response.json()["access_token"]


@pytest.fixture
def candidate_token():
    client.post("/api/auth/register", json={
        "full_name": "Test Candidate",
        "email": "candidate@test.com",
        "password": "password123",
        "role": "candidate",
    })
    response = client.post("/api/auth/login", json={
        "email": "candidate@test.com",
        "password": "password123",
    })
    return response.json()["access_token"]


# ─── Auth Tests ──────────────────────────────────────────────────────────────

def test_register_user():
    response = client.post("/api/auth/register", json={
        "full_name": "Ravi Teja",
        "email": "ravi@test.com",
        "password": "securepass",
        "role": "candidate",
    })
    assert response.status_code == 201
    assert response.json()["email"] == "ravi@test.com"


def test_login_success():
    response = client.post("/api/auth/login", json={
        "email": "ravi@test.com",
        "password": "securepass",
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_invalid_credentials():
    response = client.post("/api/auth/login", json={
        "email": "ravi@test.com",
        "password": "wrongpassword",
    })
    assert response.status_code == 401


# ─── Job Tests ───────────────────────────────────────────────────────────────

def test_create_job_as_recruiter(recruiter_token):
    response = client.post("/api/jobs/", json={
        "title": "Python Backend Developer",
        "description": "We need a FastAPI developer.",
        "location": "Bengaluru",
        "skills_required": "Python, FastAPI, PostgreSQL",
        "salary_range": "8-12 LPA",
    }, headers={"Authorization": f"Bearer {recruiter_token}"})
    assert response.status_code == 201
    assert response.json()["title"] == "Python Backend Developer"


def test_create_job_as_candidate_forbidden(candidate_token):
    response = client.post("/api/jobs/", json={
        "title": "Test Job",
        "description": "Test",
        "location": "Remote",
        "skills_required": "Python",
    }, headers={"Authorization": f"Bearer {candidate_token}"})
    assert response.status_code == 403


def test_list_jobs():
    response = client.get("/api/jobs/")
    assert response.status_code == 200
    data = response.json()
    assert "jobs" in data
    assert "total" in data


def test_filter_jobs_by_location():
    response = client.get("/api/jobs/?location=Bengaluru")
    assert response.status_code == 200


# ─── Application Tests ───────────────────────────────────────────────────────

def test_apply_to_job(candidate_token, recruiter_token):
    # Create a job first
    job_resp = client.post("/api/jobs/", json={
        "title": "FastAPI Engineer",
        "description": "Build APIs",
        "location": "Remote",
        "skills_required": "FastAPI",
    }, headers={"Authorization": f"Bearer {recruiter_token}"})
    job_id = job_resp.json()["id"]

    # Apply as candidate
    response = client.post(f"/api/applications/{job_id}/apply", json={
        "cover_letter": "I am a great fit for this role."
    }, headers={"Authorization": f"Bearer {candidate_token}"})
    assert response.status_code == 201
    assert response.json()["job_id"] == job_id


def test_double_apply_blocked(candidate_token, recruiter_token):
    job_resp = client.post("/api/jobs/", json={
        "title": "Duplicate Test Job",
        "description": "Test",
        "location": "Remote",
        "skills_required": "Python",
    }, headers={"Authorization": f"Bearer {recruiter_token}"})
    job_id = job_resp.json()["id"]

    client.post(f"/api/applications/{job_id}/apply", json={},
                headers={"Authorization": f"Bearer {candidate_token}"})
    response = client.post(f"/api/applications/{job_id}/apply", json={},
                           headers={"Authorization": f"Bearer {candidate_token}"})
    assert response.status_code == 400
