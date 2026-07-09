from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from core.database import get_db
from core.models import User
from core.schemas import ProjectCreate, ProjectResponse, ProjectWithTasks
from services.crud import (
    create_project, get_project, get_projects_by_owner,
    update_project, delete_project, get_tasks_by_project
)
from core.auth import get_current_user

router = APIRouter(prefix="/api/v1/projects", tags=["projects"])

@router.post("/", response_model=ProjectResponse)
def create_new_project(
    project: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_project(db, project, current_user.id)

@router.get("/", response_model=List[ProjectResponse])
def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_projects_by_owner(db, current_user.id)

@router.get("/{project_id}", response_model=ProjectWithTasks)
def get_project_detail(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return project

@router.put("/{project_id}", response_model=ProjectResponse)
def update_project_detail(
    project_id: int,
    project_data: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    return update_project(db, project_id, project_data)

@router.delete("/{project_id}")
def delete_project_detail(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if delete_project(db, project_id):
        return {"message": "Project deleted successfully"}
    raise HTTPException(status_code=400, detail="Could not delete project")
# services/api/routers/projects.py (добавить в конец)

from services.crud import get_project_stats

# === Статистика проекта ===
@router.get("/{project_id}/stats")
def get_project_statistics(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Статистика по проекту"""
    project = get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if project.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return get_project_stats(db, project_id)

# === Статистика по всем проектам ===
@router.get("/stats/all")
def get_all_projects_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Статистика по всем проектам пользователя"""
    projects = get_projects_by_owner(db, current_user.id)
    
    result = []
    for project in projects:
        stats = get_project_stats(db, project.id)
        result.append({
            "project_id": project.id,
            "title": project.title,
            **stats
        })
    
    return result