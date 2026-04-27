from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, jobs, applications
from app.core.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartHire API",
    description="A job board REST API with JWT auth, RBAC, and role-based access for Recruiters and Candidates.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["Jobs"])
app.include_router(applications.router, prefix="/api/applications", tags=["Applications"])


@app.get("/", tags=["Health"])
def root():
    return {"message": "SmartHire API is running", "docs": "/docs"}
