# SmartHire API 🚀

A production-ready **Job Board REST API** built with **FastAPI**, **PostgreSQL**, and **JWT authentication**. Supports role-based access control (RBAC) for Recruiters and Candidates, with full CRUD, pagination, filtering, and Docker deployment.

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI |
| Database | PostgreSQL + SQLAlchemy ORM |
| Auth | JWT Bearer Tokens (python-jose) |
| Password Hashing | bcrypt (passlib) |
| Testing | PyTest + HTTPX |
| Deployment | Docker + Docker Compose |
| CI/CD | GitHub Actions |

---

## 📦 Features

- **JWT Authentication** — Register/Login with Bearer token
- **RBAC** — Recruiter and Candidate roles with protected endpoints
- **Jobs CRUD** — Recruiters can create, update, delete job postings
- **Applications** — Candidates apply to jobs; Recruiters review and update status
- **Pagination & Filtering** — Filter jobs by location and skills
- **Dockerized** — Run the full stack with one command
- **CI/CD** — Auto tests on every push via GitHub Actions

---

## 🚀 Getting Started

### 1. Clone & Setup
```bash
git clone https://github.com/ravitejayallanki/smarthire-api.git
cd smarthire-api
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

### 2. Run with Docker (Recommended)
```bash
docker-compose up --build
```
API will be available at: `http://localhost:8000`

### 3. Run locally
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

---

## 📖 API Endpoints

| Method | Endpoint | Role | Description |
|---|---|---|---|
| POST | `/api/auth/register` | Public | Register user |
| POST | `/api/auth/login` | Public | Login, get JWT |
| GET | `/api/auth/me` | Any | Get current user |
| POST | `/api/jobs/` | Recruiter | Create job |
| GET | `/api/jobs/` | Public | List jobs (paginated) |
| GET | `/api/jobs/{id}` | Public | Get job by ID |
| PUT | `/api/jobs/{id}` | Recruiter | Update job |
| DELETE | `/api/jobs/{id}` | Recruiter | Delete job |
| POST | `/api/applications/{job_id}/apply` | Candidate | Apply to job |
| GET | `/api/applications/my-applications` | Candidate | My applications |
| GET | `/api/applications/job/{job_id}` | Recruiter | View job applicants |
| PATCH | `/api/applications/{id}/status` | Recruiter | Update app status |

Interactive docs: `http://localhost:8000/docs`

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

---

## 👤 Author

**Ravi Teja Yallanki**
- LinkedIn: [linkedin.com/in/ravi-teja-yallanki-a97376259](https://linkedin.com/in/ravi-teja-yallanki-a97376259)
- GitHub: [github.com/ravitejayallanki](https://github.com/ravitejayallanki)
