from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from core.database import get_db
from core.models import User
from core.schemas import TaskCreate, TaskResponse, TaskUpdate
from services.crud import (
    create_task, get_task, get_tasks_by_project,
    update_task, delete_task, get_project
)
from core.auth import get_current_user

router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])

@router.post("/", response_model=TaskResponse)
def create_new_task(
    task: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = get_project(db, task.project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return create_task(db, task)

@router.get("/project/{project_id}", response_model=List[TaskResponse])
def list_tasks_by_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return get_tasks_by_project(db, project_id)

@router.get("/{task_id}", response_model=TaskResponse)
def get_task_detail(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    project = get_project(db, task.project_id)
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return task

@router.put("/{task_id}", response_model=TaskResponse)
def update_task_detail(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    project = get_project(db, task.project_id)
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    update_data = task_data.dict(exclude_unset=True)
    return update_task(db, task_id, update_data)

@router.delete("/{task_id}")
def delete_task_detail(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    project = get_project(db, task.project_id)
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if delete_task(db, task_id):
        return {"message": "Task deleted successfully"}
    raise HTTPException(status_code=400, detail="Could not delete task")
# services/api/routers/tasks.py (добавить в конец)

from core.schemas import TaskFilter, PaginationParams, PaginatedResponse

# === Фильтрация задач ===
@router.post("/project/{project_id}/filter", response_model=PaginatedResponse)
def filter_project_tasks(
    project_id: int,
    filters: TaskFilter,
    pagination: PaginationParams = Depends(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Фильтрация и поиск задач с пагинацией"""
    project = get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    tasks, total = filter_tasks(db, project_id, filters, pagination)
    
    return PaginatedResponse(
        items=tasks,
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=(total + pagination.page_size - 1) // pagination.page_size
    )