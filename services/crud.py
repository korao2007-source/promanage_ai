from sqlalchemy.orm import Session
from typing import Optional, List

from core.models import User, Project, Task
from core.schemas import ProjectCreate, TaskCreate, TaskUpdate

def create_project(db: Session, project: ProjectCreate, owner_id: int) -> Project:
    db_project = Project(
        title=project.title,
        description=project.description,
        owner_id=owner_id
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return db_project

def get_project(db: Session, project_id: int) -> Optional[Project]:
    return db.query(Project).filter(Project.id == project_id).first()

def get_projects_by_owner(db: Session, owner_id: int) -> List[Project]:
    return db.query(Project).filter(Project.owner_id == owner_id).all()

def update_project(db: Session, project_id: int, project_data: dict) -> Optional[Project]:
    db_project = get_project(db, project_id)
    if db_project:
        for key, value in project_data.items():
            setattr(db_project, key, value)
        db.commit()
        db.refresh(db_project)
    return db_project

def delete_project(db: Session, project_id: int) -> bool:
    db_project = get_project(db, project_id)
    if db_project:
        db.delete(db_project)
        db.commit()
        return True
    return False

def create_task(db: Session, task: TaskCreate) -> Task:
    db_task = Task(
        title=task.title,
        description=task.description,
        project_id=task.project_id,
        assigned_to_id=task.assigned_to_id,
        status=task.status,
        priority=task.priority,
        due_date=task.due_date
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

def get_task(db: Session, task_id: int) -> Optional[Task]:
    return db.query(Task).filter(Task.id == task_id).first()

def get_tasks_by_project(db: Session, project_id: int) -> List[Task]:
    return db.query(Task).filter(Task.project_id == project_id).all()

def update_task(db: Session, task_id: int, task_data: dict) -> Optional[Task]:
    db_task = get_task(db, task_id)
    if db_task:
        for key, value in task_data.items():
            setattr(db_task, key, value)
        db.commit()
        db.refresh(db_task)
    return db_task

def delete_task(db: Session, task_id: int) -> bool:
    db_task = get_task(db, task_id)
    if db_task:
        db.delete(db_task)
        db.commit()
        return True
    return False

# services/crud.py (добавить в конец)

from core.schemas import TaskFilter, PaginationParams
from sqlalchemy import or_, and_

# === Фильтрация задач ===
def filter_tasks(
    db: Session,
    project_id: int,
    filters: TaskFilter,
    pagination: PaginationParams
) -> tuple[List[Task], int]:
    """Возвращает (список задач, общее количество)"""
    
    query = db.query(Task).filter(Task.project_id == project_id)
    
    # Применяем фильтры
    if filters.status:
        query = query.filter(Task.status == filters.status)
    
    if filters.priority:
        query = query.filter(Task.priority == filters.priority)
    
    if filters.assigned_to_id:
        query = query.filter(Task.assigned_to_id == filters.assigned_to_id)
    
    if filters.due_date_from:
        query = query.filter(Task.due_date >= filters.due_date_from)
    
    if filters.due_date_to:
        query = query.filter(Task.due_date <= filters.due_date_to)
    
    if filters.search:
        search_term = f"%{filters.search}%"
        query = query.filter(
            or_(
                Task.title.ilike(search_term),
                Task.description.ilike(search_term)
            )
        )
    
    # Считаем общее количество
    total = query.count()
    
    # Применяем пагинацию
    query = query.offset(pagination.offset).limit(pagination.page_size)
    
    return query.all(), total

# === Статистика по проекту ===
def get_project_stats(db: Session, project_id: int) -> dict:
    """Возвращает статистику по проекту"""
    tasks = db.query(Task).filter(Task.project_id == project_id).all()
    
    total = len(tasks)
    if total == 0:
        return {
            "total": 0,
            "pending": 0,
            "in_progress": 0,
            "done": 0,
            "completion_rate": 0.0,
            "by_priority": {"low": 0, "medium": 0, "high": 0}
        }
    
    # Считаем по статусам
    pending = sum(1 for t in tasks if t.status == "pending")
    in_progress = sum(1 for t in tasks if t.status == "in_progress")
    done = sum(1 for t in tasks if t.status == "done")
    
    # Считаем по приоритетам
    low = sum(1 for t in tasks if t.priority == "low")
    medium = sum(1 for t in tasks if t.priority == "medium")
    high = sum(1 for t in tasks if t.priority == "high")
    
    return {
        "total": total,
        "pending": pending,
        "in_progress": in_progress,
        "done": done,
        "completion_rate": round((done / total) * 100, 2),
        "by_priority": {"low": low, "medium": medium, "high": high}
    }