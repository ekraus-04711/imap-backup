import json
import os
import subprocess
import uuid
from datetime import datetime
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional
from sqlalchemy.orm import Session

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.memory import MemoryJobStore
from apscheduler.executors.pool import ThreadPoolExecutor

# Import DB components
from . import models, database

# Create DB tables
models.Base.metadata.create_all(bind=database.engine)

# --- Configuration ---
CONFIG_PATH = "/config/imap-backup.json"
IMAP_BACKUP_EXECUTABLE = "bin/imap-backup"

# --- Pydantic Models (API Schemas) ---
class Folder(BaseModel):
    name: str

class Account(BaseModel):
    username: str
    password: str
    local_path: str
    folders: Optional[List[Folder]] = None
    multi_fetch_size: Optional[int] = Field(default=1)
    reset_seen_flags_after_fetch: Optional[bool] = Field(default=False)

class Config(BaseModel):
    accounts: List[Account]

class JobRequest(BaseModel):
    email: str

class JobResponse(BaseModel):
    job_id: str
    status: str
    result: Optional[str] = None
    created_at: datetime
    name: str

    class Config:
        orm_mode = True

# --- Job Execution Logic ---
def run_backup_job(email: str, job_id: str, db: Session):
    """The actual function that runs the backup command and updates the DB."""
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        return # Or handle error appropriately

    job.status = "running"
    db.commit()

    command = [IMAP_BACKUP_EXECUTABLE, "single-backup", email, "--config", CONFIG_PATH]
    try:
        process = subprocess.run(
            command, capture_output=True, text=True, check=False
        )
        log = f"STDOUT:\n{process.stdout}\n\nSTDERR:\n{process.stderr}"
        job.status = "success" if process.returncode == 0 else "failed"
        job.result = log
    except Exception as e:
        job.status = "failed"
        job.result = f"An unexpected error occurred: {e}"
    finally:
        db.commit()
        db.close()

# --- Scheduler Setup ---
scheduler = BackgroundScheduler(
    jobstores={"default": MemoryJobStore()},
    executors={"default": ThreadPoolExecutor(5)}
)
scheduler.start()

# --- FastAPI App ---
app = FastAPI()

# --- Config Endpoints ---
@app.get("/api/config", response_model=Config)
def get_config():
    try:
        with open(CONFIG_PATH, "r") as f:
            data = json.load(f)
            return Config(**data)
    except FileNotFoundError:
        return Config(accounts=[])
    except (json.JSONDecodeError, TypeError) as e:
        raise HTTPException(status_code=500, detail=f"Error reading or parsing config file: {e}")

@app.put("/api/config", status_code=204)
def update_config(config: Config):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump(config.model_dump(), f, indent=2)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error writing config file: {e}")

# --- Job Endpoints ---
@app.post("/api/jobs/backup", response_model=JobResponse, status_code=202)
def schedule_backup(request: JobRequest, db: Session = Depends(database.get_db)):
    """Schedules a single backup job to run in the background."""
    job_id = str(uuid.uuid4())
    job_name = f"Backup for {request.email}"

    # Create Job in DB
    db_job = models.Job(
        id=job_id,
        name=job_name,
        status="queued",
        created_at=datetime.utcnow()
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)

    # Schedule the background task
    scheduler.add_job(
        run_backup_job,
        args=[request.email, job_id, database.SessionLocal()],
        id=job_id,
        name=job_name,
    )
    return db_job

@app.get("/api/jobs/{job_id}", response_model=JobResponse)
def get_job_status(job_id: str, db: Session = Depends(database.get_db)):
    """Retrieves the status and result of a job from the DB."""
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job

@app.post("/api/jobs/restore")
def restore(request: JobRequest):
    """Triggers a restore for a specific account (synchronous)."""
    command = [IMAP_BACKUP_EXECUTABLE, "restore", request.email, "--config", CONFIG_PATH]
    try:
        process = subprocess.run(
            command, capture_output=True, text=True, check=False
        )
        log = f"STDOUT:\n{process.stdout}\n\nSTDERR:\n{process.stderr}"
        success = process.returncode == 0
        return {"success": success, "log": log}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")
