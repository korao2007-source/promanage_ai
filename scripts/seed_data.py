# scripts/seed_data.py
from sqlalchemy.orm import Session
from core.database import SessionLocal
from core.models import User, Project, Task
from core.auth import get_password_hash

def create_test_data():
    db = SessionLocal()
    
    # Создаем тестового пользователя
    user = db.query(User).filter(User.email == "test@test.com").first()
    if not user:
        user = User(
            email="test@test.com",
            username="testuser",
            hashed_password=get_password_hash("123456")
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"✅ Создан пользователь: {user.email}")
    
    # Создаем тестовый проект
    project = Project(
        title="Тестовый проект",
        description="Проект для тестирования функциональности",
        owner_id=user.id
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    print(f"✅ Создан проект: {project.title}")
    
    # Создаем тестовые задачи
    tasks_data = [
        {"title": "Задача 1", "status": "pending", "priority": "high"},
        {"title": "Задача 2", "status": "in_progress", "priority": "medium"},
        {"title": "Задача 3", "status": "done", "priority": "low"},
        {"title": "Задача 4", "status": "pending", "priority": "medium"},
        {"title": "Задача 5", "status": "done", "priority": "high"},
    ]
    
    for task_data in tasks_data:
        task = Task(
            title=task_data["title"],
            project_id=project.id,
            status=task_data["status"],
            priority=task_data["priority"],
            assigned_to_id=user.id
        )
        db.add(task)
    
    db.commit()
    print(f"✅ Создано {len(tasks_data)} задач")
    
    db.close()
    print("🎉 Тестовые данные созданы!")

if __name__ == "__main__":
    create_test_data()