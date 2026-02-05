from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from database import SessionLocal, engine
from models import Task as TaskModel, Base  # ✅ alias ORM model

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class TaskCreate(BaseModel):
    title: str
    tag: str | None = None

class TaskOut(BaseModel):
    id: int
    title: str
    tag: str | None = None
    created_at: str
    is_done: bool


    class Config:
        from_attributes = True

class TaskUpdate(BaseModel):
    is_done: Optional[bool] = None
    title: Optional[str] = None
    tag: Optional[str] = None

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/api/tasks", response_model=List[TaskOut])
def get_tasks(db: Session = Depends(get_db)):
    return db.query(TaskModel).order_by(TaskModel.id.desc()).all()

@app.post("/api/tasks", response_model=TaskOut)
def add_task(task: TaskCreate, db: Session = Depends(get_db)):
    new_task = TaskModel(
        title=task.title,
        tag=task.tag,
        is_done=False,
        created_at=datetime.now(timezone.utc).isoformat()
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(task)
    db.commit()
    return {"deleted": True, "task_id": task_id}

@app.patch("/api/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)):
    task = db.query(TaskModel).filter(TaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if payload.title is not None:
        task.title = payload.title.strip()

    if payload.tag is not None:
        task.tag = payload.tag.strip() if payload.tag.strip() else None

    if payload.is_done is not None:
        task.is_done = payload.is_done

    db.commit()
    db.refresh(task)
    return task
